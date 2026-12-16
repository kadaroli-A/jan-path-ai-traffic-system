"""Deterministic API coverage without a live camera or external TTS."""
import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from backend import main


class DemoReliabilityTests(unittest.TestCase):
    vehicle = {
        "ambulance_id": "review-vehicle",
        "emergency_mode": True,
        "latitude": 13.0,
        "longitude": 80.2,
        "speed_kmph": 30,
        "route": ["J1"],
    }

    def setUp(self):
        with main.AMBULANCE_LOCK:
            main.AMBULANCE_STORE.clear()
        self.client = TestClient(main.app)
        self.client.post("/ambulance/update", json=self.vehicle).raise_for_status()

    def priority(self):
        with patch.object(main, "maybe_generate_tts"):
            return self.client.get("/priority-junction/review-vehicle")

    def test_wrong_direction_empty_lane_is_excluded(self):
        with patch.object(main, "get_lane_occupancy", side_effect=lambda lane: 5 if lane["lane_id"] == "L3" else 0):
            result = self.priority().json()
        self.assertEqual(result["selected_lane"], "L3")
        self.assertEqual(result["lane_occupancy"]["L1"], 0)

    def test_missing_eligible_count_does_not_select_lane(self):
        with patch.object(main, "get_lane_occupancy", side_effect=lambda lane: None if lane["lane_id"] == "L3" else 0):
            result = self.priority().json()
        self.assertIsNone(result["lane_occupancy"]["L3"])
        self.assertIsNone(result["selected_lane"])
        self.assertEqual(result["signal_action"], "NO_ACTION")

    def test_camera_exception_not_counted_as_zero(self):
        with patch.object(main, "get_lane_occupancy", side_effect=OSError("sample feed unavailable")):
            result = self.priority().json()
        self.assertTrue(all(value is None for value in result["lane_occupancy"].values()))
        self.assertEqual(result["signal_action"], "NO_ACTION")

    def test_only_known_eligible_lane_is_ranked(self):
        junction = next(item for item in main.JUNCTIONS if item["junction_id"] == "J1")
        lanes = junction["lanes"]
        with patch.object(main, "get_lane_occupancy", side_effect=lambda lane: 8 if lane["lane_id"] == "L3" else None):
            counts, selected, urgency = main.evaluate_lanes(lanes, lanes)
        self.assertEqual(selected, "L3")
        self.assertIsNone(counts["L1"])
        self.assertEqual(urgency, "NORMAL")

    def test_emergency_off_clears_priority_and_can_restart(self):
        self.client.post("/ambulance/update", json={**self.vehicle, "emergency_mode": False}).raise_for_status()
        self.assertEqual(self.priority().json()["status"], "standby")
        self.assertNotIn("review-vehicle", main.AMBULANCE_STORE)
        self.client.post("/ambulance/update", json=self.vehicle).raise_for_status()
        with patch.object(main, "get_lane_occupancy", return_value=3):
            self.assertEqual(self.priority().json()["selected_lane"], "L3")

    def test_stopped_vehicle_is_standby(self):
        self.client.post("/ambulance/update", json={**self.vehicle, "speed_kmph": 0}).raise_for_status()
        self.assertEqual(self.priority().json()["status"], "standby")
