"""Synthetic incident history. No real-world time-savings measurements."""
import time
from copy import deepcopy

incident_reports = {}


def initialize_report(ambulance_id):
    incident_reports[ambulance_id] = {
        "ambulance_id": ambulance_id,
        "junctions_activated": 0,
        "junctions_traversed": 0,
        "estimated_time_saved_sec": None,
        "lane_selections": [],
        "junction_history": [],
        "high_urgency_events": 0,
        "start_time": time.time(),
        "end_reason": None,
        "last_junction": None,
    }


def record_junction_activation(ambulance_id, junction_id, eta):
    report = incident_reports.get(ambulance_id)
    if not report or report["last_junction"] == junction_id or report["end_reason"]:
        return
    report["last_junction"] = junction_id
    report["junctions_traversed"] += 1
    report["junction_history"].append({"junction_id": junction_id, "advisory_eta_sec": eta,
                                       "lane": None, "urgency": None})


def record_lane_selection(ambulance_id, lane_id):
    report = incident_reports.get(ambulance_id)
    if not report or not report["junction_history"] or report["end_reason"]:
        return
    entry = report["junction_history"][-1]
    if entry["lane"] is not None or lane_id is None:
        return
    entry["lane"] = lane_id
    report["lane_selections"].append(lane_id)
    report["junctions_activated"] += 1


def record_high_urgency(ambulance_id, junction_id):
    report = incident_reports.get(ambulance_id)
    if not report or not report["junction_history"] or report["end_reason"]:
        return
    entry = report["junction_history"][-1]
    if entry["junction_id"] == junction_id and entry["urgency"] != "HIGH":
        entry["urgency"] = "HIGH"
        report["high_urgency_events"] += 1


def finalize_report(ambulance_id, reason="completed"):
    report = incident_reports.get(ambulance_id)
    if not report or report["end_reason"]:
        return
    duration = round(time.time() - report["start_time"])
    report["total_run_duration_sec"] = duration
    report["end_reason"] = reason
    report["summary"] = (f"Simulation {reason}: {report['junctions_traversed']} junctions traversed; "
                         f"{report['junctions_activated']} with a lane recommendation. "
                         f"Demo elapsed time: {duration} seconds. Actual time saved was not measured.")


def get_report(ambulance_id):
    report = incident_reports.get(ambulance_id)
    return deepcopy(report) if report is not None else None


def reset_report(ambulance_id):
    incident_reports.pop(ambulance_id, None)
