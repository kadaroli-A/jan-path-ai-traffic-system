import json
import logging
import math
import os
import threading
import time
import hashlib
from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field, field_validator
from typing import List
from backend.services.incident_report import (
    finalize_report,
    get_report,
    initialize_report,
    record_high_urgency,
    record_junction_activation,
    record_lane_selection,
    reset_report,
)
from backend.services.tts_service import generate_multilingual_tts
from backend.services import offline_voice

DEBUG = False
TTS_ENABLED = os.getenv("JANPATH_TTS_ENABLED", "false").lower() not in {"0", "false", "no"}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger("janpath")


def debug_print(*args):
    if DEBUG:
        print(*args)

print("Application startup")

# =========================================================
# FASTAPI APP
# =========================================================

app = FastAPI(title="Jan-Path API")

# =========================================================
# CORS FIX
# =========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================================================
# CONFIG
# =========================================================

YOLO_ENABLED = os.getenv("JANPATH_YOLO_ENABLED", "false").lower() not in {"0", "false", "no"}
debug_print("GLOBAL YOLO =", YOLO_ENABLED)

CONGESTION_THRESHOLD = 7

# =========================================================
# LOAD JUNCTIONS
# =========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "../data/junctions.json")

with open(DATA_PATH, "r") as f:
    JUNCTIONS = json.load(f)

# =========================================================
# MODELS
# =========================================================

class AmbulanceState(BaseModel):
    ambulance_id: str = Field(min_length=1, max_length=64)
    emergency_mode: bool
    latitude: float = Field(ge=-90, le=90, allow_inf_nan=False)
    longitude: float = Field(ge=-180, le=180, allow_inf_nan=False)
    speed_kmph: float = Field(ge=0, le=200, allow_inf_nan=False)
    route: List[str] = Field(max_length=50)

    @field_validator("route")
    @classmethod
    def known_junctions(cls, route):
        known = {j["junction_id"] for j in JUNCTIONS}
        if any(j not in known for j in route):
            raise ValueError("Route contains an unknown junction")
        if len(route) != len(set(route)):
            raise ValueError("Demo route must not repeat junctions")
        return route

# =========================================================
# MEMORY STORE
# =========================================================

AMBULANCE_STORE = {}
LAST_RECOMMENDATIONS = {}
SIMULATION_SPEEDUP = 20
AMBULANCE_LOCK = threading.Lock()
ADVISORY_LOCK = threading.Lock()
LAST_ADVISORY_HASH = None
GENERATION_LOCKS = {}
GENERATION_LOCKS_LOCK = threading.Lock()

AUDIO_DIR = os.path.join(BASE_DIR, "audio")

def simulation_step(seconds=1):
    """Advance synthetic positions; never operate a vehicle or a signal."""
    with AMBULANCE_LOCK:
        for ambulance_id, ambulance in list(AMBULANCE_STORE.items()):
            if not ambulance.route or ambulance.speed_kmph <= 0:
                continue
            target = next(j for j in JUNCTIONS if j["junction_id"] == ambulance.route[0])
            distance = get_distance_km(ambulance.latitude, ambulance.longitude,
                                       target["latitude"], target["longitude"])
            step_km = ambulance.speed_kmph / 3600 * SIMULATION_SPEEDUP * seconds
            if distance > max(step_km, 0.02):
                fraction = step_km / distance
                ambulance.latitude += (target["latitude"] - ambulance.latitude) * fraction
                ambulance.longitude += (target["longitude"] - ambulance.longitude) * fraction
                continue
            ambulance.latitude, ambulance.longitude = target["latitude"], target["longitude"]
            reached = ambulance.route.pop(0)
            decision = LAST_RECOMMENDATIONS.pop(ambulance_id, None)
            # Reports record the decision actually returned to a dashboard,
            # not a new random lane count generated after arrival.
            if decision is None or decision["junction_id"] != reached:
                decision = {}
            record_junction_activation(ambulance_id, reached, decision.get("eta"))
            record_lane_selection(ambulance_id, decision.get("selected_lane"))
            if decision.get("urgency") == "HIGH":
                record_high_urgency(ambulance_id, reached)
            if not ambulance.route:
                finalize_report(ambulance_id)


def simulate_ambulance():
    while True:
        try:
            simulation_step()
        except Exception:
            logger.exception("Simulation tick failed")
        time.sleep(1)

# =========================================================
# ROOT
# =========================================================

@app.get("/")
def root():
    
    return {"message": "Jan-Path backend running"}

# =========================================================
# UPDATE AMBULANCE
# =========================================================

@app.post("/ambulance/update")
def update_ambulance(state: AmbulanceState):
    with AMBULANCE_LOCK:
        if not state.emergency_mode:
            previous = AMBULANCE_STORE.pop(state.ambulance_id, None)
            LAST_RECOMMENDATIONS.pop(state.ambulance_id, None)
            if previous is not None and previous.route:
                finalize_report(state.ambulance_id, reason="stopped")
            return {"status": "standby", "ambulance_id": state.ambulance_id}

        previous = AMBULANCE_STORE.get(state.ambulance_id)
        if previous is None or not previous.route:
            initialize_report(state.ambulance_id)
        LAST_RECOMMENDATIONS.pop(state.ambulance_id, None)
        AMBULANCE_STORE[state.ambulance_id] = state
        if not state.route:
            finalize_report(state.ambulance_id)

    debug_print("UPDATED ROUTE:", state.route)
    debug_print("STORE KEYS:", AMBULANCE_STORE.keys())
    debug_print(
        "POST POS:",
        state.latitude,
        state.longitude
    )


    return {
        "status": "updated",
        "ambulance_id": state.ambulance_id
    }


# =========================================================
# GET AMBULANCE
# =========================================================

@app.get("/ambulance/{ambulance_id}")
def get_ambulance(ambulance_id: str):

    if ambulance_id not in AMBULANCE_STORE:
        return {"error": "not found"}

    return AMBULANCE_STORE[ambulance_id]

# =========================================================
# DIRECTION DETECTION
# =========================================================

def get_route_direction(current_junction, next_junction):

    dx = next_junction["longitude"] - current_junction["longitude"]
    dy = next_junction["latitude"] - current_junction["latitude"]

    debug_print(
        f"ROUTE: {current_junction['junction_id']} -> {next_junction['junction_id']}"
    )
    debug_print(f"DX = {dx}")
    debug_print(f"DY = {dy}")

    if abs(dx) > abs(dy):
        direction = "right" if dx > 0 else "left"
    else:
        direction = "straight"

    debug_print(f"DIRECTION = {direction}")

    return direction

# =========================================================
# FILTER LANES
# =========================================================

def filter_lanes_by_direction(junction, direction):

    return [
        lane
        for lane in junction["lanes"]
        if direction in lane["direction"]
    ]

# =========================================================
# MOCK YOLO
# =========================================================

def mock_occupancy(lane):
    # Stable illustrative counts, explicitly not observations.
    return {"j2_lane1.mp4": 0, "j2_lane2.mp4": 6, "j2_lane3.mp4": 4,
            "j3_lane1.mp4": 2, "j3_lane2.mp4": 3, "j3_lane3.mp4": 8}.get(
        lane.get("video"), {"L1": 0, "L2": 5, "L3": 4}.get(lane["lane_id"], 4)
    )


def get_lane_occupancy(lane):

    debug_print("YOLO ENABLED =", YOLO_ENABLED)
    debug_print("VIDEO =", lane.get("video"))
    debug_print("BEFORE YOLO")

    if YOLO_ENABLED:
        if not lane.get("video"):
            return None
        # Keep the simulated demo and API boot independent of detector dependencies.
        from backend.services.yolo_service import run_yolo_nth_frame

        count = run_yolo_nth_frame(
            lane["video"],
            n=10
        )

        debug_print("AFTER YOLO")       
        debug_print("COUNT =", count)

        return count

    count = mock_occupancy(lane)

    debug_print("MOCK COUNT =", count)

    return count
    
    debug_print("CURRENT JUNCTION:", junction["junction_id"])
    debug_print("ROUTE:", ambulance.route)
    debug_print("FINAL DIRECTION:", direction)

# =========================================================
# OCCUPANCY EVALUATION
# =========================================================

def evaluate_lanes(all_lanes, valid_lanes):
    occupancy = {}
    for lane in all_lanes:
        lane_id = lane["lane_id"]
        try:
            count = get_lane_occupancy(lane)
            # Distinguish an observed zero from absent or invalid data.
            occupancy[lane_id] = count if type(count) is int and count >= 0 else None
        except Exception:
            logger.warning("Occupancy unavailable for %s", lane_id, exc_info=True)
            occupancy[lane_id] = None

    observations = {
        lane["lane_id"]: occupancy[lane["lane_id"]]
        for lane in valid_lanes
        if occupancy[lane["lane_id"]] is not None
    }
    selected = min(observations, key=lambda lane_id: (observations[lane_id], lane_id)) if observations else None
    all_known = bool(valid_lanes) and len(observations) == len(valid_lanes)
    high = all_known and all(count >= CONGESTION_THRESHOLD for count in observations.values())
    return occupancy, selected, "HIGH" if high else "NORMAL"


# =========================================================
# SIGNAL ACTION
# =========================================================

def decide_signal_action(selected_lane, urgency):

    if selected_lane is None:
        return "NO_ACTION"

    if urgency == "HIGH":
        return f"FORCE_GREEN_{selected_lane}"

    return f"PRIORITY_GREEN_{selected_lane}"

# =========================================================
# ADVISORY
# =========================================================

def generate_advisory(selected_lane, eta, urgency):

    if selected_lane is None:
        return {
            "tamil": "வழி கிடைக்கவில்லை.",
            "english": "No clear lane available.",
            "hindi": "कोई स्पष्ट लेन उपलब्ध नहीं है।"
        }

    lane_map_ta = {
        "L1": "இடது வழித்தடத்தில் உள்ள வாகனங்கள்",
        "L2": "நடுப்பாதையில் உள்ள வாகனங்கள்",
        "L3": "வலது வழித்தடத்தில் உள்ள வாகனங்கள்",
        "L4": "திருப்பும் பாதையில் உள்ள வாகனங்கள்"
    }

    lane_map_en = {
        "L1": "Vehicles in the left lane",
        "L2": "Vehicles in the middle lane",
        "L3": "Vehicles in the right lane",
        "L4": "Vehicles in the turning lane"
    }

    lane_map_hi = {
        "L1": "बाईं लेन के वाहन",
        "L2": "मध्य लेन के वाहन",
        "L3": "दाईं लेन के वाहन",
        "L4": "मुड़ने वाली लेन के वाहन"
    }

    lane_ta = lane_map_ta.get(selected_lane, "அனைத்து வாகனங்களும்")
    lane_en = lane_map_en.get(selected_lane, "All vehicles")
    lane_hi = lane_map_hi.get(selected_lane, "सभी वाहन")

    if urgency == "HIGH":

        tamil = (
            f"கவனம்! அவசர ஆம்புலன்ஸ் இன்னும் {eta} வினாடிகளில் "
            f"இந்த சந்திப்பை அடையும். "
            f"{lane_ta} பாதுகாப்பாக ஓரமாக நகர்ந்து "
            f"ஆம்புலன்ஸுக்கு உடனடியாக வழி விடுங்கள்."
        )

        english = (
            f"Attention! Emergency ambulance will reach the junction in "
            f"{eta} seconds. {lane_en}, please move safely aside and "
            f"give way immediately."
        )

        hindi = (
            f"सावधान! एम्बुलेंस {eta} सेकंड में इस चौराहे पर पहुंचेगी। "
            f"{lane_hi}, कृपया सुरक्षित रूप से किनारे होकर "
            f"एम्बुलेंस को तुरंत रास्ता दें।"
        )

    else:

        tamil = (
            f"கவனம்! அவசர ஆம்புலன்ஸ் இன்னும் {eta} வினாடிகளில் "
            f"இந்த சந்திப்பை அடையும். "
            f"{lane_ta} தயவுசெய்து பாதுகாப்பாக "
            f"ஓரமாக நகர்ந்து வழி விடுங்கள்."
        )

        english = (
            f"Attention! Emergency ambulance will reach the junction in "
            f"{eta} seconds. {lane_en}, please move aside safely."
        )

        hindi = (
            f"सावधान! एम्बुलेंस {eta} सेकंड में इस चौराहे पर पहुंचेगी। "
            f"{lane_hi}, कृपया सुरक्षित रूप से रास्ता दें।"
        )

    return {
        "tamil": tamil,
        "english": english,
        "hindi": hindi
    }
# =========================================================
# DISTANCE
# =========================================================

def get_distance_km(lat1, lon1, lat2, lon2):

    R = 6371

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2 +
        math.cos(math.radians(lat1)) *
        math.cos(math.radians(lat2)) *
        math.sin(dlon / 2) ** 2
    )

    a = min(1.0, max(0.0, a))
    c = 2 * math.atan2(
        math.sqrt(a),
        math.sqrt(1 - a)
    )

    return R * c



# =========================================================

# ETA
# =========================================================

def get_traffic_multiplier():

    from zoneinfo import ZoneInfo
    hour = datetime.now(ZoneInfo("Asia/Kolkata")).hour

    if 8 <= hour <= 10 or 17 <= hour <= 19:
        return 1.5

    elif 12 <= hour <= 14:
        return 1.3

    return 1.2


def calculate_eta(distance_km, speed_kmph):

    if speed_kmph <= 0:
        return float("inf")

    eta = (distance_km / speed_kmph) * 3600

    

    debug_print("DISTANCE =", distance_km)
    debug_print("SPEED =", speed_kmph)
    debug_print("ETA =", eta)

    eta *= get_traffic_multiplier()

    debug_print("FINAL ETA =", round(eta))
    debug_print("----------------------")
    return round(eta)


def hash_advisory(advisory):
    try:
        advisory_json = json.dumps(
            advisory,
            sort_keys=True,
            separators=(",", ":"),
        )
    except Exception:
        advisory_json = str(advisory)

    return hashlib.sha256(
        advisory_json.encode("utf-8")
    ).hexdigest()


def _audio_paths():
    return [
        os.path.join(AUDIO_DIR, f"advisory_{lang}.mp3")
        for lang in ["tamil", "english", "hindi"]
    ]


def _all_audio_exists():
    return all(os.path.exists(path) for path in _audio_paths())


def _acquire_generation_lock(advisory_hash):
    with GENERATION_LOCKS_LOCK:
        lock = GENERATION_LOCKS.get(advisory_hash)
        if lock is None:
            lock = threading.Lock()
            GENERATION_LOCKS[advisory_hash] = lock
    return lock.acquire(blocking=False)


def _release_generation_lock(advisory_hash):
    with GENERATION_LOCKS_LOCK:
        lock = GENERATION_LOCKS.get(advisory_hash)
    if lock is None:
        return
    try:
        lock.release()
    except RuntimeError:
        pass
    with GENERATION_LOCKS_LOCK:
        if not lock.locked():
            GENERATION_LOCKS.pop(advisory_hash, None)


def _generate_tts_with_hash(advisory, advisory_hash):
    import threading
    import traceback
    print(f"[BACKGROUND THREAD {threading.get_ident()}] Thread started", flush=True)
    try:
        print(f"[BACKGROUND THREAD {threading.get_ident()}] Calling generate_multilingual_tts()", flush=True)
        generated = generate_multilingual_tts(advisory)
        print(f"[BACKGROUND THREAD {threading.get_ident()}] generate_multilingual_tts() returned: {generated}", flush=True)

        if any(generated.values()):
            logger.info("TTS Generated")
            with ADVISORY_LOCK:
                LAST_ADVISORY_HASH = advisory_hash
            return "generated"

        if _all_audio_exists():
            logger.info("Using Cached Audio")
            with ADVISORY_LOCK:
                LAST_ADVISORY_HASH = advisory_hash
            return "cached"

        logger.warning("No new TTS generated and no cached audio is available")
        return "error"

    except Exception as exc:
        print(f"[BACKGROUND THREAD {threading.get_ident()}] EXCEPTION OCCURRED:", flush=True)
        traceback.print_exc()
        err_text = str(exc)
        if "402" in err_text or "rate limit" in err_text.lower():
            logger.warning("Sarvam Rate Limited: %s", err_text)
        else:
            logger.warning("Sarvam TTS error: %s", err_text)
        return "error"
    finally:
        print(f"[BACKGROUND THREAD {threading.get_ident()}] Thread finished", flush=True)
        _release_generation_lock(advisory_hash)


def maybe_generate_tts(advisory, background=False):
    global LAST_ADVISORY_HASH
    import threading
    print(f"[MAIN THREAD {threading.get_ident()}] maybe_generate_tts() ENTERED with background={background}", flush=True)

    if advisory is None:
        return "none"

    advisory_hash = hash_advisory(advisory)

    with ADVISORY_LOCK:
        if advisory_hash == LAST_ADVISORY_HASH and _all_audio_exists():
            logger.info("Skipped Duplicate Advisory")
            return "same"
        if advisory_hash == LAST_ADVISORY_HASH:
            logger.info("Advisory unchanged but audio missing; regenerating")

    if background:
        if not _acquire_generation_lock(advisory_hash):
            return "scheduled"

        print(f"[MAIN THREAD {threading.get_ident()}] Starting background thread for TTS generation", flush=True)
        threading.Thread(
            target=_generate_tts_with_hash,
            args=(advisory, advisory_hash),
            daemon=True,
        ).start()
        print(f"[MAIN THREAD {threading.get_ident()}] Background thread started - returning 'scheduled'", flush=True)

        return "scheduled"

    if not _acquire_generation_lock(advisory_hash):
        return "scheduled"

    return _generate_tts_with_hash(advisory, advisory_hash)



# =========================================================
# CORE LOGIC
# =========================================================

def get_priority_junction(ambulance):
    route_ids = ambulance.route

    debug_print("ROUTE =", route_ids)
    debug_print("ROUTE TYPE =", type(route_ids))
    debug_print("ROUTE LENGTH =", len(route_ids))

    if not route_ids:
        logger.warning("No route found for ambulance %s", ambulance.ambulance_id)
        return {
            "status": "no_route",
            "junction": None
        }

    target_junction_id = route_ids[0]
    junction = next(
        (j for j in JUNCTIONS if j["junction_id"] == target_junction_id),
        None,
    )

    if junction is None:
        logger.warning("Target junction not found: %s", target_junction_id)
        return {
            "status": "no_route",
            "junction": None
     }

    debug_print("CHECKING:", junction["junction_id"])

    distance = get_distance_km(
        ambulance.latitude,
        ambulance.longitude,
        junction["latitude"],
        junction["longitude"],
    )

    debug_print(
        f"DISTANCE TO {junction['junction_id']} = "
        f"{round(distance, 3)} km"
    )

    if ambulance.speed_kmph <= 0:
        return {"status": "standby", "junction": None}

    # Approaching a junction at the same coordinates is a valid zero-ETA snapshot.

    eta = calculate_eta(
        distance,
        ambulance.speed_kmph,
    )

    if len(route_ids) > 1:
        next_junction_id = route_ids[1]
        next_junction = next(
            (j for j in JUNCTIONS if j["junction_id"] == next_junction_id), None
        )
        if next_junction is None:
            return {"status": "no_route", "junction": None}

        direction = get_route_direction(
            junction,
            next_junction,
        )

        debug_print("\n====================")
        debug_print("CURRENT:", junction["junction_id"])
        debug_print("NEXT:", next_junction["junction_id"])
        debug_print("DIRECTION:", direction)
        debug_print("====================\n")
    else:
        direction = "right"

    all_lanes = junction["lanes"]
    valid_lanes = filter_lanes_by_direction(
        junction,
        direction,
    )

    lane_occupancy, selected_lane, urgency = evaluate_lanes(all_lanes, valid_lanes)

    signal_action = decide_signal_action(
        selected_lane,
        urgency,
    )

    advisory = generate_advisory(
        selected_lane,
        eta,
        urgency,
    )

    debug_print("JUNCTION:", junction["junction_id"])
    debug_print("ETA:", eta)
    debug_print("DIRECTION:", direction)
    debug_print("VALID:", [x["lane_id"] for x in valid_lanes])
    debug_print("SELECTED:", selected_lane)
    debug_print("-------------------")

    return {
        "junction_id": junction["junction_id"],
        "location": junction["location"],
        "junction_lat": junction["latitude"],
        "junction_lon": junction["longitude"],
        "simulation_speedup": SIMULATION_SPEEDUP,
        "eta": int(eta),
        "ambulance_lat": ambulance.latitude,
        "ambulance_lon": ambulance.longitude,
        "direction": direction,
        "valid_lanes": valid_lanes,
        "lane_occupancy": lane_occupancy,
        "occupancy_mode": "video" if YOLO_ENABLED else "simulated",
        "selected_lane": selected_lane,
        "urgency": urgency,
        "signal_action": signal_action,
        "advisory": advisory,
    }


# =========================================================
# PRIORITY JUNCTION API
# =========================================================

@app.get("/priority-junction/{ambulance_id}")
def priority_junction(ambulance_id: str):

    # Copy ambulance state under lock to avoid race with simulator popping route
    with AMBULANCE_LOCK:
        if ambulance_id not in AMBULANCE_STORE:
            return {"status": "standby", "junction": None}

        stored = AMBULANCE_STORE[ambulance_id]
        class _AmbCopy:
            pass

        amb = _AmbCopy()
        amb.ambulance_id = stored.ambulance_id
        amb.latitude = stored.latitude
        amb.longitude = stored.longitude
        amb.speed_kmph = stored.speed_kmph
        amb.route = list(stored.route)

    debug_print(
        "API POS:",
        amb.latitude,
        amb.longitude
    )
    debug_print("ROUTE =", amb.route)
    debug_print("ROUTE LENGTH =", len(amb.route))
    result = get_priority_junction(amb)

    debug_print("\nFINAL RESULT")
    debug_print(result)
    debug_print("==============")

    if result and result.get("status") == "standby":
        return result

    if not result or result.get("status"):
        return {
            "status": "no junction found"
        }

    with AMBULANCE_LOCK:
        if AMBULANCE_STORE.get(ambulance_id) is not stored or stored.route != amb.route:
            return {"status": "standby", "junction": None}
        LAST_RECOMMENDATIONS[ambulance_id] = result.copy()

    result["voice_enabled"] = TTS_ENABLED
    result["offline_voice_enabled"] = offline_voice.available() and not TTS_ENABLED
    if not TTS_ENABLED:
        return result

    tts_status = maybe_generate_tts(result.get("advisory"), background=True)
    if tts_status in {"same", "cached"}:
        logger.info("Using Cached Audio")
    elif tts_status == "scheduled":
        logger.info("TTS generation scheduled")
    elif tts_status == "error":
        logger.info("TTS unavailable")

    return result


# =========================================================
# INCIDENT REPORT
# =========================================================

@app.get("/incident-report/{ambulance_id}")
def incident_report(ambulance_id: str):

    with AMBULANCE_LOCK:
        report = get_report(ambulance_id)

    if report is None:
        return {
            "error": "report not found"
        }

    return report


@app.get("/offline-advisory/{ambulance_id}/{junction_id}/{language}")
def offline_advisory(ambulance_id: str, junction_id: str, language: str):
    if not offline_voice.available() or TTS_ENABLED:
        raise HTTPException(status_code=503, detail="Offline voice unavailable")
    if language not in offline_voice.LANGUAGES:
        raise HTTPException(status_code=422, detail="Unsupported language")
    with AMBULANCE_LOCK:
        ambulance = AMBULANCE_STORE.get(ambulance_id)
        last = LAST_RECOMMENDATIONS.get(ambulance_id)
        if (not ambulance or not ambulance.route or ambulance.route[0] != junction_id
                or not last or last.get("junction_id") != junction_id):
            raise HTTPException(status_code=409, detail="Advisory no longer active")
        text = (last.get("advisory") or {}).get(language)
    if not text:
        raise HTTPException(status_code=404, detail="No advisory text")
    try:
        wav = offline_voice.render_wav(language, text)
    except Exception:
        logger.warning("Offline speech unavailable", exc_info=True)
        raise HTTPException(status_code=503, detail="Offline speech unavailable; use text")
    with AMBULANCE_LOCK:
        current = AMBULANCE_STORE.get(ambulance_id)
        if current is not ambulance or not current.route or current.route[0] != junction_id:
            raise HTTPException(status_code=409, detail="Advisory no longer active")
    return Response(wav, media_type="audio/wav", headers={"Cache-Control": "no-store"})


def _serve_audio(filename):
    path = os.path.join(AUDIO_DIR, filename)
    if not TTS_ENABLED or not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="Voice unavailable; use text advisory")
    return FileResponse(path, media_type="audio/mpeg")


@app.get("/audio/advisory.mp3")
def get_advisory_audio():
    return _serve_audio("advisory.mp3")


@app.get("/audio/advisory_tamil.mp3")
def get_advisory_tamil_audio():
    return _serve_audio("advisory_tamil.mp3")


@app.get("/audio/advisory_english.mp3")
def get_advisory_english_audio():
    return _serve_audio("advisory_english.mp3")


@app.get("/audio/advisory_hindi.mp3")
def get_advisory_hindi_audio():
    return _serve_audio("advisory_hindi.mp3")
# =========================================================
# START SIMULATOR
# =========================================================

@app.on_event("startup")
def start_simulator():
    if os.getenv("JANPATH_SIMULATOR_ENABLED", "true").lower() not in {"0", "false", "no"}:
        threading.Thread(target=simulate_ambulance, daemon=True).start()