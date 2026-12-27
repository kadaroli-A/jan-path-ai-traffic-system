"""Run local same-origin demo over HTTP, checking actual served production bundle and API.
Requires a production build with REACT_APP_API_BASE_URL=/api.
"""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time

import httpx

ROOT = Path(__file__).resolve().parents[1]
VEHICLE = {"ambulance_id": "AMB001", "emergency_mode": True, "latitude": 13.015,
           "longitude": 80.21, "speed_kmph": 45, "route": ["J2", "J3"]}


def main():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env = {**os.environ, "JANPATH_TTS_ENABLED": "false", "JANPATH_YOLO_ENABLED": "false"}
    process = subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.demo:app",
                                "--host", "127.0.0.1", "--port", str(port)],
                               cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        with httpx.Client(base_url=f"http://127.0.0.1:{port}", timeout=5, trust_env=False) as client:
            for _ in range(50):
                try:
                    response = client.get("/")
                    if response.status_code == 200:
                        break
                except httpx.TransportError:
                    pass
                time.sleep(0.2)
            else:
                raise RuntimeError("Demo server did not start")
            assert 'id="root"' in response.text
            manifest = client.get("/asset-manifest.json").raise_for_status().json()
            for asset in manifest["entrypoints"]:
                r = client.get("/" + asset).raise_for_status()
                assert len(r.content) > 1000
            client.post("/api/ambulance/update", json=VEHICLE).raise_for_status()
            snapshots = {}
            for _ in range(90):
                data = client.get("/api/priority-junction/AMB001").raise_for_status().json()
                if data.get("junction_id"):
                    snapshots[data["junction_id"]] = data
                    assert data["selected_lane"] == "L3"
                    assert data["occupancy_mode"] == "simulated"
                    assert data["voice_enabled"] is False
                    assert str(data["eta"]) in data["advisory"]["english"]
                report = client.get("/api/incident-report/AMB001").raise_for_status().json()
                if report.get("end_reason") == "completed":
                    break
                time.sleep(0.5)
            else:
                raise RuntimeError("Mission did not complete")
            assert set(snapshots) == {"J2", "J3"}
            assert report["junctions_traversed"] == 2
            assert report["lane_selections"] == ["L3", "L3"]
            assert report["high_urgency_events"] == 1
            assert report["estimated_time_saved_sec"] is None
            assert client.get("/api/priority-junction/AMB001").json()["status"] == "no junction found"
            client.post("/api/ambulance/update", json=VEHICLE).raise_for_status()
            assert client.get("/api/priority-junction/AMB001").json()["junction_id"] == "J2"
            client.post("/api/ambulance/update", json={**VEHICLE, "emergency_mode": False}).raise_for_status()
            assert client.get("/api/priority-junction/AMB001").json()["status"] == "standby"
            assert client.get("/api/incident-report/AMB001").json()["end_reason"] == "stopped"
            print(json.dumps({"status": "PASS", "production_assets": len(manifest["entrypoints"]),
                              "junctions": [snapshots[x]["junction_id"] for x in ("J2", "J3")],
                              "report": report}, indent=2, ensure_ascii=False))
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


if __name__ == "__main__":
    main()
