# JAN-PATH

**Direction-aware lane recommendations for a simulated ambulance.**

JAN-PATH is a React and FastAPI prototype. It uses a sample ambulance route, ETA, and labeled **simulated** vehicle counts to recommend a lane at the upcoming junction. It does not detect real ambulances, receive live GPS, or control traffic signals.

## How it works

1. The dashboard sends a sample ambulance update to the API when it opens. The backend simulator advances the ambulance along its route.
2. The API uses route and ETA to select the upcoming junction, then filters out lanes that do not serve the ambulance's intended direction.
3. It recommends the least congested compatible lane **with a known vehicle count**. A quiet lane going the wrong way is still rejected. If no compatible lane has a known count, it makes no recommendation: **unknown is not zero**.
4. The dashboard shows the recommendation and a text advisory, then displays an incident report when the simulation ends. Turning emergency mode off clears the active recommendation.

## Demo screenshots

Captured from the local text-only simulation.

**Direction comes first.** L1 has zero vehicles, but it does not support the simulated ambulance's right turn. JAN-PATH recommends L3 instead.

![Simulated lane decision: L3 is selected for the right turn even though L1 has zero vehicles](screenshots/simulated-lane-decision.jpg)

**Completed incident report.** All figures are from a simulated run, not measurements from real traffic.

![Completed incident report for the simulated ambulance route](screenshots/simulation-incident-report.jpg)

## Run the local text demo

Clone this repository and open two terminals. This demo does **not** require a Sarvam key, a webcam, or sample videos. The map uses OpenStreetMap tiles, so the base map needs an internet connection.

**Terminal 1 — API, from the repository root**

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
python -m pip install fastapi uvicorn python-dotenv httpx
JANPATH_TTS_ENABLED=false JANPATH_YOLO_ENABLED=false python -m uvicorn backend.main:app --port 8000
```

On Windows PowerShell, use these commands instead:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install fastapi uvicorn python-dotenv httpx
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

## Tests and deployment

- Backend regression tests: `python -m unittest discover -s tests -v` from the repository root.
- Frontend production build: `npm run build` from `Frontend&Dashboard`.
- To point a hosted frontend at an API, set `REACT_APP_API_BASE_URL` to the deployed API's HTTPS URL **before** building. By default, the dashboard targets `http://127.0.0.1:8000`. Building the frontend does not deploy either service.
- The supported portfolio demo is the local text flow. Live cloud voice and public hosting are not verified. Optional YOLOv8 mode uses separately supplied sample footage, not a live camera feed.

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
