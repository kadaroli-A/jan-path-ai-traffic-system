# JAN-PATH

**AI-assisted emergency vehicle traffic intelligence — a local simulation prototype.**

JAN-PATH is a final-year ECE project built with React and FastAPI. It simulates an ambulance approaching junctions on a supplied route and recommends a compatible lane using route direction, estimated arrival time and vehicle occupancy. It provides multilingual advisory text, optional offline synthetic speech and a post-mission report.

> **Simulation only.** The showcase uses synthetic coordinates and route. The default mode uses simulated counts; the local YOLO mode uses actual detections from prerecorded sample videos. It does not detect real ambulances, receive live GPS/CCTV, control traffic lights, provide driver navigation, or operate on public roads. The signal display is explanatory, not an instruction sent to hardware. It is not a production emergency-dispatch or safety system.

## What is implemented

| Component | Current showcase |
| --- | --- |
| Route and ETA | A sample ambulance follows J2 (Kathipara) → J3 (Teynampet). The simulator advances at 20× demonstration speed; ETA is modelled. |
| Lane decision | A deterministic direction-aware rule filters incompatible lanes and chooses the least congested eligible lane **with a known count**. |
| Occupancy | Fixed, labelled **SIMULATED** lane counts in the default mode; **VIDEO SAMPLE** counts in YOLO mode. Unknown occupancy is not interpreted as zero vehicles. |
| Dashboard | React/Leaflet visualization, junction and signal illustrations, lane recommendations, urgency, connection recovery, and Stop simulation / Start or replay. |
| Advisory | Tamil, English and Hindi text; offline neural Tamil Voice B and optional eSpeak NG English/Hindi audio. A stale or stopped mission clears its recommendation and playback. |
| Incident report | Traversed junctions, actual returned lane recommendations, urgency and end reason. The report does not claim measured travel-time savings. |
| Computer vision | Verified local YOLOv8 CPU inference on prerecorded samples; actual detected counts feed the lane decision. The default simulation remains available without model dependencies. |

A sample mission is seeded by the dashboard when it opens. The API selects the next junction, estimates arrival from the synthetic position and speed, determines an illustrative required direction, filters out incompatible or unknown-count lanes and returns the recommended lane. The dashboard polls for updates; a disconnect clears the old recommendation and retries. At mission completion, the report records the last decision actually returned for each junction.

### Architecture

```mermaid
flowchart LR
   UI["React dashboard"] -->|"Sample route and position"| API["FastAPI"]
   API --> SIM["Synthetic ambulance simulator"]
   SIM --> RULES["ETA + direction + known-count filter"]
   COUNTS["Simulated counts or YOLO sample-video detections"] --> RULES
   RULES --> UI
   RULES --> ADVICE["Tamil / English / Hindi advisory text"]
   ADVICE --> VOICE["Offline neural Tamil / local eSpeak NG WAV"]
   ADVICE --> UI
   VOICE --> UI
   RULES --> REPORT["Simulation incident report"]
   REPORT --> UI
```

The direction heuristic is an illustrative route-segment rule (including an assumed right turn at the destination), not road-navigation geometry. Fixed J2 counts are L1=0, L2=6, L3=4; J3 counts are L1=2, L2=3, L3=8. Both select L3 for the example right-turn route; J2 excludes the empty but incompatible left-turn lane.

### Final demo screenshots (2 January 2027)

Actual Windows-laptop browser captures from the final YOLO video-sample run. This is the synthetic demonstration, not deployed traffic control.

**Dashboard with actual sample-video detections and route-aligned lane selection.**

![JAN-PATH final YOLO dashboard](screenshots/final-yolo-dashboard.jpg)

**Completed incident report:** two junctions traversed, L3 recommended twice, both high urgency, no measured real-world time savings.

![JAN-PATH final incident report](screenshots/final-incident-report.jpg)


## Run locally

Requirements: Python 3.12 (or compatible Python 3.x), Node.js and npm, and a modern browser. The initial dependency installation and OpenStreetMap tiles need internet; the simulated route, lane counts, text and incident report do not. No paid API, camera, GPS device, sample footage or YOLO model is needed for the default demo.

Clone the full repository:

```bash
git clone https://github.com/kadaroli-A/jan-path-ai-traffic-system.git
cd jan-path-ai-traffic-system
python -m venv .venv
```

### Option A — one-window showcase (recommended)

Build the production dashboard with a same-origin API, then serve both from FastAPI.

Linux/macOS:

```bash
source .venv/bin/activate
python -m pip install -r requirements-demo.txt
cd "Frontend&Dashboard"
npm ci
REACT_APP_API_BASE_URL=/api npm run build
cd ..
JANPATH_TTS_ENABLED=false JANPATH_YOLO_ENABLED=false python -m uvicorn backend.demo:app --host 127.0.0.1 --port 8000
```

Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-demo.txt
cd "Frontend&Dashboard"
npm ci
$env:REACT_APP_API_BASE_URL = "/api"
npm run build
cd ..
$env:JANPATH_TTS_ENABLED = "false"
$env:JANPATH_YOLO_ENABLED = "false"
.\.venv\Scripts\python.exe -m uvicorn backend.demo:app --host 127.0.0.1 --port 8000
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). API documentation is at [http://127.0.0.1:8000/api/docs](http://127.0.0.1:8000/api/docs). The production `build/` directory is generated locally and intentionally not tracked in Git.

### Option B — separate development frontend and API

Install the Python demo requirements as above, then open two terminals.

**Terminal 1, repository root (Linux/macOS):**

```bash
source .venv/bin/activate
JANPATH_TTS_ENABLED=false JANPATH_YOLO_ENABLED=false python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

**Terminal 1, Windows PowerShell instead:**

```powershell
$env:JANPATH_TTS_ENABLED = "false"
$env:JANPATH_YOLO_ENABLED = "false"
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

**Terminal 2, repository root (all systems):**

```bash
cd "Frontend&Dashboard"
npm ci
npm start
```

Open [http://localhost:3000](http://localhost:3000), keeping the API terminal open. Separate development API docs are at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs). The frontend API base defaults to `http://127.0.0.1:8000`; remove an earlier `REACT_APP_API_BASE_URL=/api` shell override when switching to this split-server mode.

### Local YOLOv8 sample-video dashboard (verified on 2 January 2027)

This mode uses actual CPU detections on prerecorded video, not live CCTV, object tracking or real-world signal control. A fresh clone includes nine silent, approximately 0.8-second excerpts of the same three original project traffic videos in [public-samples/](public-samples/README.md), and automatically selects that set when the full-length original local files are absent. Both the bundled excerpts and the full-length original footage returned 3, 7, 26 detections. Use `--public-samples` to select the bundled pack explicitly. The same YOLO code measures both. For custom local footage, place your own appropriately licensed `j2_lane1.mp4` through `j2_lane3.mp4` and `j3_lane1.mp4` through `j3_lane3.mp4` in `yolo-test/`. The original low/medium/high samples yielded **3, 7, 26** detected vehicles at both junctions; these are measured example results, not hardcoded values. The service samples the tenth frame by default and caches counts for unchanged sample files; replacing a file invalidates its cached count. Unavailable footage is unknown, not zero.

Install the normal demo dependencies, then the tested free CPU stack in an isolated environment:

```bash
python -m pip install --upgrade pip
python -m pip install --index-url https://pypi.org/simple --extra-index-url https://download.pytorch.org/whl/cpu "torch==2.12.0+cpu" "torchvision==0.27.0+cpu"
python -m pip install "ultralytics==8.4.62"
```

Build the React dashboard for `/api` as above. No AWS account, paid API or GPU is needed. Use the existing local checkpoint or set `JANPATH_YOLO_MODEL` to a trusted local weights file; `JANPATH_VIDEO_DIR` optionally points to your local sample-video directory.

```bash
python scripts/run_local_yolo.py
```

Open `http://127.0.0.1:8000/` after the sample counts print and the server starts. The launcher precomputes counts before serving the dashboard so model startup cannot time out the first frontend poll. If samples or dependencies are unavailable, explicitly restart with `python scripts/run_local_yolo.py --simulated` for labeled fallback counts. Use the offline eSpeak NG environment setting below for local speech.

**Verified on 2 January:** actual YOLO detections, J2/J3 API, Windows browser mission through both junctions, completed incident report, and separate non-silent Tamil/English/Hindi WAV responses while in YOLO mode. 38 Python tests (including four new sample tests) and 7 React tests passed; production build passed. The full mission is still a synthetic demonstration, and no actual time-savings or detector accuracy claim is made.

### Optional free offline Tamil / English / Hindi advisory audio

The default demo is text-only until the offline voice executable is configured. Tamil uses the bundled, user-selected neural Voice B (pre-rendered Piper Tamil announcements); English and Hindi use the local eSpeak NG engine. No additional Tamil model installation is needed. For local offline audio, install or extract [official eSpeak NG](https://github.com/espeak-ng/espeak-ng/releases) with its language data. Set the executable path **before** starting either backend:

Linux/macOS:

```bash
export JANPATH_OFFLINE_TTS_EXECUTABLE="$(command -v espeak-ng)"
```

Windows PowerShell (replace the example path with the installed executable):

```powershell
$env:JANPATH_OFFLINE_TTS_EXECUTABLE = "C:\path\to\espeak-ng.exe"
```

Keep `JANPATH_TTS_ENABLED=false` and `JANPATH_YOLO_ENABLED=false` (or PowerShell equivalents). Restart the backend. In an active simulation select **Speak Tamil**, **Speak English** or **Speak Hindi**. Use **Stop voice** to cancel. The server returns audio for its current advisory, not arbitrary user-provided text. Tamil uses whole-sentence, lane/urgency-specific neural WAV recordings; exact rapidly changing ETA remains on the dashboard rather than being spoken in Tamil. English and Hindi retain their dynamic ETA narration. See [Tamil audio attribution and regeneration](backend/assets/tamil_advisories/README.md). Stale junctions and stopped simulations cannot request active advisory audio. Missing or unavailable eSpeak NG leaves text readable.

The voice is synthetic, not the Sarvam cloud voice. The cloud/Sarvam and legacy pyttsx3 fallback paths remain optional and disabled in the default demo; cloud credentials and paid calls are not needed. Actual offline WAV playback was verified on the Windows laptop on 27 December 2026.

### Checklist for a college or interview demo

1. Open the dashboard. Confirm the occupancy panel is marked **SIMULATED**.
2. Observe J2: zero-count L1 is incompatible; active recommended lane is L3.
3. Observe J3: same lane L3, high urgency and multilingual text.
4. If eSpeak NG is configured, select one language during an active advisory and test **Stop voice**.
5. The completed mission shows two traversed junctions, L3/L3, a completed end reason, and no measured time savings.
6. Select **Start / replay**, then **Stop simulation**. The lane recommendation and advisory must clear. A lost API connection similarly clears stale guidance.
7. Keep the sample local; explain that the demonstration is simulated and does not control signals.

## API reference

For the one-window build, prefix these routes with `/api`. `backend.main` serves them without this prefix in split-server mode.

| Method | Route | Purpose |
| --- | --- | --- |
| GET | `/` | API readiness response |
| POST | `/ambulance/update` | Update the simulated ambulance state or stop the mission |
| GET | `/ambulance/{ambulance_id}` | Current synthetic ambulance position and route |
| GET | `/priority-junction/{ambulance_id}` | Current recommendation or standby |
| GET | `/incident-report/{ambulance_id}` | Simulation report |
| GET | `/offline-advisory/{ambulance_id}/{junction_id}/{language}` | On-demand current advisory WAV (bundled Tamil neural voice; eSpeak NG for English and Hindi) |

## Tests and verified status

See [final showcase verification (2 January 2027)](FINAL_VERIFICATION.md) for the 45 passing tests, actual original-video detections, directional and unknown-occupancy checks, and multilingual offline voice results.

From the repository root (Python demo dependencies installed):

```bash
python -m unittest discover -s tests -v
```

From `Frontend&Dashboard/` (after `npm ci`):

```bash
CI=true npm test -- --watchAll=false --runInBand
REACT_APP_API_BASE_URL=/api npm run build
```

In Windows PowerShell use `$env:CI = "true"` and `$env:REACT_APP_API_BASE_URL = "/api"` before the corresponding npm commands.

Then, from the repository root, exercise the real same-origin HTTP API and generated assets:

```bash
python scripts/smoke_demo.py
```

The HTTP smoke launches the local server, verifies production entrypoints, runs the accelerated J2 → J3 mission, checks the report and stop/replay behaviour, then shuts down. Cloud TTS and YOLO are disabled for this verification.

**27 December 2026 Windows verification:** GitHub implementation commit `9f98321` includes the tested offline voice and reliability fixes. Both original laptop project folders were synchronized then; 34 Python tests, 7 React/Jest tests, a production build and actual local HTTP mission passed. Local Tamil, English and Hindi WAV playback was verified on that laptop. See [release notes](RELEASE_NOTES.md). The 2 January 2027 run supersedes this historical baseline.

**31 December 2026 clean-checkout verification:** At the same implementation commit, 34 Python tests and 7 React/Jest tests passed again on Linux. The production same-origin build compiled, and the actual HTTP smoke served both assets, completed J2 → J3 in 28 seconds of demonstration time, selected L3 twice, recorded one high-urgency event, reported no measured time savings, and passed stop/replay. A separate real eSpeak NG 1.52.0 API test returned non-silent Tamil, English and Hindi WAVs and rejected stale voice after stop (HTTP 409). No cloud inference or paid API was used. This Linux verification does not replace a fresh physical-laptop or Android playback check.

**Limitations:** No public deployment, real camera/road/GPS integration, actual traffic signal control, field performance or emergency safety certification has been verified. No claim of actual time saved or guaranteed audio output is made. Browser map availability and optional speech depend on their respective local and network dependencies. The API uses in-memory shared simulation state, open CORS and no user authentication; do not expose it as a public production service.

## Project layout

| Path | Purpose |
| --- | --- |
| `Frontend&Dashboard/` | React dashboard, Leaflet map, connection/replay logic and frontend tests |
| `backend/main.py` | FastAPI simulation and lane decisions |
| `backend/demo.py` | Local same-origin delivery of the generated React build |
| `backend/services/` | Reports and optional voice / sample-video components |
| `data/junctions.json` | Sample junctions, lane directions and optional video filenames |
| `requirements-demo.txt` | Minimal supported simulation dependencies |
| `tests/` | Backend regression and voice fallback tests |
| `scripts/smoke_demo.py` | Local HTTP mission verification |
| `yolo-test/` | Historical optional sample-video experiments; existing tracked YOLOv8n checkpoint |
| `screenshots/` | Final and historical local demo captures |

The legacy `requirements.txt` is a broad historical environment export; use `requirements-demo.txt` for the documented showcase. The existing `yolo-test/yolov8n.pt` is a legacy checkpoint already tracked in Git; it is not loaded during the default simulation. Original footage and the eSpeak NG binary are not bundled; the permission-confirmed original-video excerpt pack is included. YOLO sample-video operation was reverified on the Windows laptop on 2 January 2027. Use appropriately licensed footage and a trusted checkpoint; the original sample videos are kept local and not bundled; the same original video sources are included as separately credited short excerpts. Do not commit credentials, private footage, transient generated audio, new model weights or local dependency folders. Reviewed, licensed Tamil announcement assets are deliberately bundled.

Earlier voice-fallback and deployment notes remain in the repository for development history, not as a production guarantee or the current setup procedure. Follow this README and [release notes](RELEASE_NOTES.md) for the verified showcase.

Final-year ECE project · Mailam Engineering College, affiliated with Anna University.
