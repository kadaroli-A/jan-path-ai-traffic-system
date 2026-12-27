# JAN-PATH

**Direction-aware lane recommendations for a simulated ambulance.**

JAN-PATH is a React and FastAPI prototype. It uses a sample ambulance route, ETA, and labeled **simulated** vehicle counts to recommend a lane at the upcoming junction. It does not detect real ambulances, receive live GPS, or control traffic signals.

## How it works

1. The dashboard sends a sample ambulance update to the API when it opens. The backend simulator advances the ambulance along its route.
2. The API uses route and ETA to select the upcoming junction, then filters out lanes that do not serve the ambulance's intended direction.
3. It recommends the least congested compatible lane **with a known vehicle count**. A quiet lane going the wrong way is still rejected. If no compatible lane has a known count, it makes no recommendation: **unknown is not zero**.
4. The dashboard shows the recommendation and a text advisory, then displays an incident report when the simulation ends. Turning emergency mode off clears the active recommendation.

## Earlier demo screenshots (Dec 19 baseline)

Captured from the earlier local text-only simulation. The updated incident report no longer claims time saved.

**Direction comes first.** L1 has zero vehicles, but it does not support the simulated ambulance's right turn. JAN-PATH recommends L3 instead.

![Simulated lane decision: L3 is selected for the right turn even though L1 has zero vehicles](screenshots/simulated-lane-decision.jpg)

**Completed incident report.** Historical screenshot only. This older report showed an ETA-based time-saved value; the current report explicitly says actual time saved was not measured.

![Completed incident report for the simulated ambulance route](screenshots/simulation-incident-report.jpg)

## Run the local text demo

Clone this repository and open two terminals. This demo does **not** require a Sarvam key, a webcam, or sample videos. The map uses OpenStreetMap tiles, so the base map needs an internet connection.

**Terminal 1 — API, from the repository root**

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
python -m pip install -r requirements-demo.txt
JANPATH_TTS_ENABLED=false JANPATH_YOLO_ENABLED=false python -m uvicorn backend.main:app --port 8000
```

On Windows PowerShell, use these commands instead:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-demo.txt
$env:JANPATH_TTS_ENABLED = "false"
$env:JANPATH_YOLO_ENABLED = "false"
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --port 8000
```

**Terminal 2 — dashboard, from the repository root**

```bash
cd "Frontend&Dashboard"
npm ci
npm start
```

Open [localhost:3000](http://localhost:3000). The demo starts when the dashboard loads. Look for the **SIMULATED** occupancy label, the lane recommendation, and then the incident report. The API documentation is at [localhost:8000/docs](http://127.0.0.1:8000/docs).

## One-window local showcase (recommended)

From the repository root, install Python dependencies (`python -m pip install -r requirements-demo.txt`). In `Frontend&Dashboard`, run `npm ci`, then build for the same-origin API:
- Linux/macOS: `REACT_APP_API_BASE_URL=/api npm run build`
- Windows PowerShell: `$env:REACT_APP_API_BASE_URL="/api"; npm run build`

Return to the repository root and run `python -m uvicorn backend.demo:app --host 127.0.0.1 --port 8000`. Open http://127.0.0.1:8000. The UI starts a synthetic J2 → J3 mission and supports Stop simulation and Start / replay. No paid API, camera or sample footage is needed. The map tiles may need internet; the simulated route, counts, and report do not. The mission is accelerated 20× for demonstration; modelled ETA is not wall-clock arrival time or measured time savings.

The direction heuristic is an illustrative route-segment rule (including an assumed right turn at the destination), not real road-navigation geometry. The fixed J2 counts are L1=0, L2=6, L3=4; J3 counts are L1=2, L2=3, L3=8. Both select L3 for the demo right-turn route, with J3 high urgency. A report records the actual last returned recommendation for each visited junction; no recommendation is recorded when no valid observation was returned.

## Optional free offline voice

The default remains text-only, with no paid API or camera. To enable on-demand synthetic Tamil, English and Hindi speech, install or extract [eSpeak NG](https://github.com/espeak-ng/espeak-ng/releases) from its official release and set `JANPATH_OFFLINE_TTS_EXECUTABLE` to the full path of `espeak-ng` (on Windows, `espeak-ng.exe`) before launching the backend. Keep `JANPATH_TTS_ENABLED=false` and `JANPATH_YOLO_ENABLED=false`. The engine is an external dependency and is not bundled in this repository.

In an active simulation, select **Speak Tamil**, **Speak English**, or **Speak Hindi**. The server synthesizes its current advisory to WAV locally, not arbitrary user text. The player stops stale speech when the junction changes, the mission stops, or the connection is lost. Select **Stop voice** to cancel. If the engine is missing or unavailable, text remains accessible. The offline voice is synthetic, not the Sarvam cloud voice.

## Tests and deployment

- Backend regression tests: `python -m unittest discover -s tests -v` from the repository root.
- Frontend regression tests: `CI=true npm test -- --watchAll=false --runInBand` from `Frontend&Dashboard` (PowerShell: set `$env:CI="true"` first).
- Same-origin HTTP mission smoke: `python scripts/smoke_demo.py` from the root after the /api production build.
- Frontend production build: `npm run build` from `Frontend&Dashboard`.
- To point a hosted frontend at an API, set `REACT_APP_API_BASE_URL` to the deployed API's HTTPS URL **before** building. By default, the dashboard targets `http://127.0.0.1:8000`. Building the frontend does not deploy either service.
- The supported portfolio demo is the local simulation, with cloud TTS and YOLO defaulting to off. The optional eSpeak NG offline voice was verified on Windows. Live cloud voice and public hosting are not verified. Optional YOLOv8 mode uses separately supplied sample footage, not a live camera feed.

## Main API endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/ambulance/update` | Update the simulated ambulance state |
| GET | `/priority-junction/{ambulance_id}` | Read the lane recommendation or standby state |
| GET | `/incident-report/{ambulance_id}` | Read the simulation report |

## Project layout

| Directory | Purpose |
| --- | --- |
| `Frontend&Dashboard/` | React dashboard and Leaflet map |
| `backend/` | FastAPI, simulator, lane logic, and report generation |
| `data/` | Sample junction and route data |
| `tests/` | Backend regression and voice-fallback tests |
| `screenshots/` | Demo captures |

Final-year ECE project · Mailam Engineering College, affiliated with Anna University.
