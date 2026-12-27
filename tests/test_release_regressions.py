"""API and deterministic simulation regression cases."""
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from backend import main
from backend.services.incident_report import incident_reports


class ReleaseRegressionTests(unittest.TestCase):
    vehicle = {"ambulance_id": "AMB001", "emergency_mode": True,
               "latitude": 13.015, "longitude": 80.21, "speed_kmph": 45,
               "route": ["J2", "J3"]}

    def setUp(self):
        with main.AMBULANCE_LOCK:
            main.AMBULANCE_STORE.clear()
            main.LAST_RECOMMENDATIONS.clear()
            incident_reports.clear()
        self.client = TestClient(main.app)
        self.client.post("/ambulance/update", json=self.vehicle).raise_for_status()

    def state(self):
        return self.client.get("/ambulance/AMB001").json()

    def priority(self):
        with patch.object(main, "YOLO_ENABLED", False), patch.object(main, "TTS_ENABLED", False):
            return self.client.get("/priority-junction/AMB001").json()

    def report(self):
        return self.client.get("/incident-report/AMB001").json()

    def test_invalid_input_rejected_without_corrupting_active_route(self):
        for override in ({"route": ["J2", "NOT_A_JUNCTION"]}, {"route": ["J2", "J2"]},
                         {"latitude": 99}, {"longitude": -181}, {"speed_kmph": -1}):
            reply = self.client.post("/ambulance/update", json={**self.vehicle, **override})
            self.assertEqual(reply.status_code, 422)
        self.assertEqual(self.state()["route"], ["J2", "J3"])
        self.assertEqual(self.priority()["junction_id"], "J2")

    def test_replay_and_report_use_same_lane_per_junction(self):
        first = self.priority()
        self.assertEqual(first["selected_lane"], "L3")
        self.assertEqual(first["lane_occupancy"]["L1"], 0)
        self.assertEqual(first["lane_occupancy"], self.priority()["lane_occupancy"])
        self.assertEqual((first["junction_lat"], first["junction_lon"]), (13.0108, 80.2037))
        main.simulation_step(seconds=10)
        second = self.priority()
        self.assertEqual(second["junction_id"], "J3")
        self.assertEqual(second["selected_lane"], "L3")
        self.assertEqual(second["urgency"], "HIGH")
        main.simulation_step(seconds=60)
        self.assertEqual(self.priority()["status"], "no junction found")
        r = self.report()
        self.assertEqual(r["junctions_traversed"], 2)
        self.assertEqual(r["junctions_activated"], 2)
        self.assertEqual(r["lane_selections"], ["L3", "L3"])
        self.assertEqual([x["junction_id"] for x in r["junction_history"]], ["J2", "J3"])
        self.assertIsNone(r["estimated_time_saved_sec"])
        self.assertEqual(r["end_reason"], "completed")
        self.assertEqual(r["high_urgency_events"], 1)
        self.client.post("/ambulance/update", json={**self.vehicle, "emergency_mode": False})
        self.assertEqual(self.report()["end_reason"], "completed")
        self.client.post("/ambulance/update", json=self.vehicle)
        self.assertEqual(self.report()["junctions_traversed"], 0)

    def test_zero_speed_never_moves(self):
        self.client.post("/ambulance/update", json={**self.vehicle, "speed_kmph": 0})
        before = self.state()
        main.simulation_step(seconds=100)
        self.assertEqual(before, self.state())

    def test_crossing_without_observation_not_counted_as_recommendation(self):
        main.simulation_step(seconds=100)
        self.assertEqual(self.report()["junctions_traversed"], 1)
        self.assertEqual(self.report()["junctions_activated"], 0)
        self.assertIsNone(self.report()["junction_history"][0]["lane"])

    def test_stop_and_inflight_decision_cannot_reactivate(self):
        original = main.get_priority_junction
        def stop_during_compute(state):
            result = original(state)
            main.update_ambulance(main.AmbulanceState(**{**self.vehicle, "emergency_mode": False}))
            return result
        with patch.object(main, "get_priority_junction", side_effect=stop_during_compute):
            self.assertEqual(self.priority()["status"], "standby")
        self.assertNotIn("AMB001", main.LAST_RECOMMENDATIONS)
        self.assertEqual(self.report()["end_reason"], "stopped")

    def test_route_advanced_during_recommendation_discards_previous_junction(self):
        original = main.get_priority_junction
        def advance_during_compute(state):
            result = original(state)
            main.simulation_step(seconds=100)
            return result
        with patch.object(main, "get_priority_junction", side_effect=advance_during_compute):
            self.assertEqual(self.priority()["status"], "standby")
        self.assertEqual(self.state()["route"], ["J3"])

    def test_demo_j4_mock_lanes_work_without_video_filename(self):
        self.client.post("/ambulance/update", json={**self.vehicle, "route": ["J4"]})
        result = self.priority()
        self.assertEqual(result["selected_lane"], "L3")
        self.assertTrue(all(isinstance(x, int) for x in result["lane_occupancy"].values()))

    def test_missing_audio_is_not_internal_server_error(self):
        with patch.object(main, "TTS_ENABLED", False):
            self.assertEqual(self.client.get("/audio/advisory_english.mp3").status_code, 404)

    def test_report_snapshot_cannot_mutate_internal_state(self):
        from backend.services.incident_report import get_report
        get_report("AMB001")["junctions_traversed"] = 99
        self.assertEqual(self.report()["junctions_traversed"], 0)
