# JAN-PATH — React dashboard

This dashboard displays a **local simulated ambulance mission**, not a live traffic-control or GPS system. The default API uses synthetic lane counts, route and position; the signal display is explanatory. For the full project architecture, supported local launch, offline voice and verification instructions, see the [repository README](../README.md).

## Development

Start the FastAPI simulation on loopback according to the root README. From this directory:

```bash
npm ci
npm start
```

Open http://localhost:3000. The default API base is http://127.0.0.1:8000. React 18, Tailwind, Axios, Leaflet and OpenStreetMap are already configured; no Tailwind reinitialization is needed. A network connection is needed for the OpenStreetMap base tiles.

The dashboard starts a synthetic J2 → J3 mission, filters incompatible lanes using the backend result, shows Tamil/English/Hindi advisory text and a simulation report, and supports Stop simulation / Start or replay. A lost connection clears stale recommendations. Optional eSpeak NG speech controls appear only when configured and available on the backend.

## Build and test

```bash
CI=true npm test -- --watchAll=false --runInBand
REACT_APP_API_BASE_URL=/api npm run build
```

For PowerShell, set `$env:CI = "true"` and `$env:REACT_APP_API_BASE_URL = "/api"` before the corresponding npm commands. The production output is generated in `build/` and is not checked into source control. The `/api` base is for the one-window FastAPI/React showcase; launch `backend.demo:app` from the repository root as documented there.

Do not expose this demo as a production traffic control service. It does not operate real signals, receive live vehicle/camera inputs, or guarantee emergency advisory playback.
