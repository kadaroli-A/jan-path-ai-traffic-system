import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend import main
from backend.services.incident_report import incident_reports


class OfflineVoiceTests(unittest.TestCase):
    vehicle = {"ambulance_id": "AMB001", "emergency_mode": True,
               "latitude": 13.015, "longitude": 80.21, "speed_kmph": 45, "route": ["J2", "J3"]}

    def setUp(self):
        with main.AMBULANCE_LOCK:
            main.AMBULANCE_STORE.clear()
            main.LAST_RECOMMENDATIONS.clear()
            incident_reports.clear()
        self.client = TestClient(main.app)
        self.client.post("/ambulance/update", json=self.vehicle).raise_for_status()

    def priority(self):
        with patch.object(main, "YOLO_ENABLED", False), patch.object(main, "TTS_ENABLED", False):
            return self.client.get("/priority-junction/AMB001").json()

    def test_disabled_and_missing_language(self):
        with patch.object(main.offline_voice, "available", return_value=False):
            self.assertFalse(self.priority()["offline_voice_enabled"])
            self.assertEqual(self.client.get("/offline-advisory/AMB001/J2/tamil").status_code, 503)
        with patch.object(main.offline_voice, "available", return_value=True):
            self.assertEqual(self.client.get("/offline-advisory/AMB001/J2/unknown").status_code, 422)

    def test_three_languages_are_current_advisory(self):
        with patch.object(main.offline_voice, "available", return_value=True), patch.object(main, "TTS_ENABLED", False):
            result = self.priority()
            self.assertTrue(result["offline_voice_enabled"])
            for language in ["tamil", "english", "hindi"]:
                with patch.object(main.offline_voice, "render_wav", return_value=b"RIFFtestWAVE") as render:
                    r = self.client.get(f"/offline-advisory/AMB001/J2/{language}")
                    self.assertEqual(r.status_code, 200)
                    self.assertEqual(r.headers["content-type"], "audio/wav")
                    render.assert_called_once_with(language, result["advisory"][language])

    def test_old_junction_rejected_after_route_change(self):
        with patch.object(main.offline_voice, "available", return_value=True), patch.object(main, "TTS_ENABLED", False):
            self.priority(); main.simulation_step(seconds=10)
            self.assertEqual(self.client.get("/offline-advisory/AMB001/J2/english").status_code, 409)

    def test_stop_during_generation_rejects_stale_audio(self):
        with patch.object(main.offline_voice, "available", return_value=True), patch.object(main, "TTS_ENABLED", False):
            self.priority()
            def stop_then_render(*_):
                self.client.post("/ambulance/update", json={**self.vehicle, "emergency_mode": False})
                return b"RIFFtestWAVE"
            with patch.object(main.offline_voice, "render_wav", side_effect=stop_then_render):
                self.assertEqual(self.client.get("/offline-advisory/AMB001/J2/english").status_code, 409)
