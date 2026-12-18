# 🚑 JAN-PATH

## AI-Assisted Emergency Vehicle Traffic Intelligence System

> **JAN-PATH is a FastAPI and React prototype that recommends one direction-compatible lane for a simulated ambulance. It does not control real traffic signals.**
>
> The portfolio demo uses sample ambulance data and labeled simulated lane counts. Optional YOLO analysis uses sample footage, not a live camera feed.

---

## 📌 Problem Statement

Emergency vehicles often lose valuable time due to traffic congestion, delayed signal clearance, and poor traffic coordination in urban environments.

Conventional traffic systems react only after an ambulance reaches an intersection, resulting in unnecessary delays that can directly impact emergency response.

**JAN-PATH** explores how earlier lane-priority recommendations could help: it uses a simulated ambulance’s route and ETA to recommend one lane and display an advisory on the dashboard.

---

## 💡 Solution Overview

JAN-PATH processes updates from an ambulance simulator and displays its decision on the dashboard.

The system:

- Predicts ambulance ETA
- Selects the upcoming junction for the recommendation
- Uses labeled synthetic counts in the demo, with optional YOLOv8 analysis of sample footage
- Filters valid lanes based on travel direction
- Selects the least congested compatible lane with a known count
- Provides multilingual voice advisories
- Displays a signal-priority recommendation without actuating a signal
- Generates an automatic incident report after completion

---

# ✨ Key Features

- 🚑 Live Ambulance Route Simulation
- ⏱️ Real-Time ETA Prediction
- 🚦 Route-Aware Junction Selection
- ↔️ Direction-Aware Lane Filtering
- 🤖 YOLOv8 Vehicle Detection
- 🛣️ AI-Based Lane Selection
- 🚥 Simulated Signal Priority Advisory
- 🔊 Multilingual Voice Advisory
- 📊 Automatic Incident Report Generation
- 🌐 Live Interactive Dashboard
- 🗺️ OpenStreetMap Integration
- ⚡ FastAPI REST Backend

---

# 🏗️ System Architecture

```mermaid
graph TD

A[🚑 Emergency Vehicle Simulator] --> B[FastAPI Backend]

B --> C[ETA Engine]
B --> D[Junction Decision Engine]
B --> E[Direction Filter]
B --> F[YOLOv8 Lane Occupancy]
B --> G[Lane Selection Engine]
B --> H[Signal Priority Logic]
B --> I[Multilingual Voice Advisory]
B --> J[Incident Report Generator]

F --> G
G --> H
H --> I

C --> K[React Dashboard]
D --> K
F --> K
G --> K
H --> K
I --> K
J --> K

K --> L[🗺️ Live Chennai Map]
K --> M[⏱️ Emergency ETA]
K --> N[🤖 AI Decision Reasoning]
K --> O[🚦 Traffic Lane Matrix]
K --> P[📹 AI Vision Analytics]
K --> Q[🚥 Signal Intersection]
K --> R[🔊 Public Voice Advisory]
K --> S[📊 Incident Report Panel]

I --> T[Sarvam AI]
I --> U[Local pyttsx3]
U --> V[Cached MP3]

B -. Future Integration .-> W[Smart City Infrastructure]
```

### System Workflow

1. The Ambulance Simulator continuously updates the emergency vehicle location.

2. The FastAPI backend calculates the Estimated Time of Arrival (ETA) for upcoming junctions.

3. When the ETA reaches the configured threshold, the Junction Decision Engine selects the upcoming intersection for the advisory.

4. The Direction Filter identifies only the lanes that support the ambulance's intended movement.

5. The portfolio demo uses labeled simulated lane counts. Optional YOLOv8 analysis can estimate counts from sample traffic videos.

6. The Lane Selection Engine selects the least congested direction-compatible lane with a known count. If every compatible count is unavailable, it makes no recommendation.

7. The dashboard shows the selected lane’s simulated priority. It does not send a command to a traffic signal.

8. Sarvam AI generates multilingual emergency announcements with automatic local TTS and cached MP3 fallback.

9. After the emergency route is completed, the Incident Report Generator summarizes the operation and displays the results on the React dashboard.

---

# 🛠️ Tech Stack

| Category | Technologies |
|-----------|--------------|
| Frontend | React, JavaScript, Tailwind CSS |
| Backend | FastAPI, Python |
| AI | YOLOv8, Sarvam AI |
| Voice | Sarvam TTS, Local pyttsx3 Fallback |
| Maps | Leaflet, OpenStreetMap |
| Server | Uvicorn |
| Version Control | Git, GitHub |

---

# 📂 Project Structure

```text
JAN-PATH
│
├── Frontend&Dashboard/
├── backend/
│   ├── services/
│   ├── main.py
│   └── ...
├── data/
├── tests/
├── yolo-test/
├── requirements.txt
└── README.md
```

---

# ⚙️ Installation & Setup

Clone the repository

```bash
git clone https://github.com/kadaroli-A/jan-path-ai-traffic-system.git
```

Navigate into the project

```bash
cd jan-path-ai-traffic-system
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

# ▶️ Run Backend

```bash
uvicorn backend.main:app --reload
```

---

# 📡 API Documentation

| Method | Endpoint | Description |
|----------|-------------------------------|--------------------------------|
| POST | `/ambulance/update` | Update ambulance GPS location |
| GET | `/priority-junction/{ambulance_id}` | Retrieve intelligent junction decision |
| GET | `/incident-report/{ambulance_id}` | Generate incident report |
| GET | `/audio/advisory.mp3` | Download multilingual advisory audio |

---

# 🖥️ Dashboard Features

The React dashboard provides real-time visualization of the emergency traffic management process.

### Dashboard includes

- Live Emergency ETA
- Interactive Chennai Map
- AI Decision Reasoning
- Junction Status
- Direction-Based Lane Selection
- Traffic Lane Matrix
- YOLO AI Vision Analytics
- Signal Priority Panel
- Live Public Announcement
- Multilingual Voice Advisory
- Incident Report
- System Metrics

---

# 🤖 AI Components

## 🚗 YOLOv8 Vehicle Detection

Detects vehicles from traffic videos and estimates lane occupancy for intelligent lane selection.

---

## 🛣️ Lane Selection Engine

Selects the optimal lane by considering:

- Vehicle density
- Lane compatibility
- Emergency travel direction

---

## 🔊 Sarvam AI Voice

Generates multilingual emergency announcements.

Supported Languages:

- Tamil
- English
- Hindi

---

## 🔄 Voice Fallback System

Designed for reliable operation.

Voice Pipeline

```text
Sarvam AI
      ↓
Local pyttsx3
      ↓
Cached MP3
```

This ensures uninterrupted demonstrations even when cloud services are unavailable.

---

## 📊 Incident Report Generator

Automatically summarizes the emergency mission including:

- Junctions Activated
- Estimated Time Saved
- Lane Selection History
- High Urgency Events
- Total Run Duration

---

# 📸 Demo Screenshots

## Dashboard Overview

![Dashboard Overview](screenshots/dashboard-overview.jpg)



---

## YOLO Lane Occupancy Analysis

![YOLO Lane Detection](screenshots/lane-occupancy.jpg)




---

## AI Vision & Signal Priority

![AI Vision](screenshots/ai-vision.jpg)



---

## Multilingual Voice Advisory

![Voice Advisory](screenshots/voice-advisory.jpg)



---

## Incident Report

![Incident Report](screenshots/incident-report.jpg)



---

# 📦 Demo Assets

Traffic videos used for YOLO lane occupancy testing are **not included** in this repository due to GitHub file size limitations.

Place the required MP4 files inside:

```text
yolo-test/
```

before running the YOLO modules.

---

# 🔮 Future Scope

- Live GPS Integration
- Smart City Infrastructure Integration
- Real CCTV Camera Support
- Adaptive Traffic Prediction
- Multi-Ambulance Coordination
- V2X Communication
- Cloud Deployment

---

# 👥 Team

**Final Year Project**

Department of Electronics and Communication Engineering

Mailam Engineering College

Affiliated to Anna University, Chennai


---

# 📄 License

This project is developed for academic, educational, and research purposes.

---

## ⭐ Support

If you found this project interesting, consider giving this repository a ⭐ on GitHub.

### Repeatable portfolio demo

The dashboard is an advisory simulation. It does not operate traffic signals.
Set `JANPATH_YOLO_ENABLED=false` on the API server for synthetic counts; the
dashboard labels these **SIMULATED**. Video mode uses bundled/locally supplied
sample footage, not a live camera feed. If footage or a count is unavailable,
the lane is not treated as empty. If no eligible lane has a count, the API
returns no signal recommendation.

To share a deployed dashboard, set `REACT_APP_API_BASE_URL` to the HTTPS URL
of your deployed API **before** building the frontend. If unset, it defaults
to `http://127.0.0.1:8000` for local use. Both the dashboard and voice requests
use this setting. The build alone does not deploy either service.

Smoke/regression tests (no live detector or TTS provider required):
`python -m unittest discover -s tests -v`.
