"""Cross-check retained G5/G6 receipts; not a fresh replay or archive reattestation."""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REL = Path("reports/g5_source_scenario_20261204")


def audit(root=ROOT):
    hashes = {}

    def read(name):
        raw = (Path(root) / REL / name).read_bytes()
        hashes[name] = hashlib.sha256(raw).hexdigest()
        return json.loads(raw)

    def need(condition, reason):
        if not condition:
            raise ValueError(reason)

    def exact(actual, expected, reason):
        need(type(actual) is type(expected) and actual == expected, reason)

    def passed(name, *, flag_only=False):
        r = read(name)
        if not flag_only or "status" in r:
            exact(r.get("status"), "passed", name + " status")
        # The two older fault receipts have no status field; the explicit
        # rejection, recovery and non-publication flags are checked below.
        for field in ("full_g5_acceptance", "full_g6_acceptance",
                      "independent_ev_validation", "independent_physical_ev_fault_validation"):
            if field in r:
                exact(r[field], False, name + " scope inflation")
        return r

    clean = passed("clean_checkout_replay.json")
    replay = passed("combined_workflows_replay.json")
    timing = passed("combined_workflow_timing.json")
    recovery = passed("full_companion_fault_recovery.json")
    warning = passed("archive_warning_lifecycle.json")
    duplicate = passed("duplicate_missing_recovery.json")
    late = passed("expanded_scenario_delayed_observation.json", flag_only=True)
    integrity = passed("expanded_scenario_recovery.json", flag_only=True)
    timeout = passed("expanded_scenario_timeout.json")
    propagation = passed("combined_failure_propagation.json")
    browser = passed("archive_dashboard_browser.json")
    expected_sources = {"TripA01", "TripA03", "TripA04", "TripA13", "TripA14",
                        "TripA17", "TripA18", "TripA24", "Bearing1_1", "Bearing1_2",
                        "Bearing2_1", "Bearing2_2", "Bearing3_1", "Bearing3_2",
                        "inverter", "thermal", "charging", "motor"}
    need(set(clean["streams"]) == expected_sources, "source inventory mismatch")
    need(all(isinstance(v, str) and re.fullmatch(r"[0-9a-f]{64}", v)
             for v in clean["streams"].values()), "invalid stream digest")
    for actual in (clean["reproduced_published_streams"], replay["source_streams_identical"],
                   timing["source_streams_matched"], recovery["sources_completed_before_nasa_failure"],
                   warning["streams_hash_verified"], duplicate["recovery_streams_match"],
                   late["recovery_output_streams_verified"], integrity["recovery_output_streams_verified"],
                   timeout["recovery_streams_verified"], recovery["charging_fault"]["sources_completed"]):
        exact(actual, 18, "source count mismatch")
    exact(clean["pinned_archives"], 5, "original archive count")
    exact(replay["charging_reference_rows"], 155841, "charging reference count")
    exact(replay["charging_runtime_rows"], 560329, "charging runtime count")
    exact(timing["charging_runtime_rows"], replay["charging_runtime_rows"], "charging timing count")
    exact(replay["nasa_evaluation_rows"], 7136, "NASA evaluation count")
    exact(timing["nasa_policy_rows"], replay["nasa_evaluation_rows"], "NASA timing count")
    exact(recovery["charging_fault"]["nasa_policy_rows"], replay["nasa_evaluation_rows"], "NASA recovery count")
    for key, value in timing["verified_stream_sha256"].items():
        need(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value), "invalid output digest")
        exact(recovery["rechecked_output_sha256"][key], value, "recovery output digest mismatch")
    exact(set(timing["verified_stream_sha256"]) == {"charging/charging_runtime_results.jsonl",
          "nasa_soh/prequential_predictions.csv"}, True, "companion digest inventory")
    exact(replay["charging_runtime_sha256"], timing["verified_stream_sha256"]["charging/charging_runtime_results.jsonl"], "charging replay digest")
    sparse = warning["results"]["sparse"]["counts"]
    exact(sparse["records"], 10957, "record count")
    exact(sparse["unavailable"], 228, "unavailable count")
    exact(sparse["original_reviews"], 80, "review count")
    exact(sparse["original_notifications"], 4, "notification count")
    exact(sparse["no_review_observed"] + sparse["review_observed"] + sparse["unavailable"], sparse["records"], "record accounting")
    exact(sparse["review_observed"], sparse["original_reviews"], "review accounting")
    exact(warning["reverse_source_order_matches"], True, "source isolation")
    for r in (late, integrity):
        exact(r["success_report_published_on_failure"], False, "failed source published")
        exact(r["failed_run_do_not_consume"], True, "failed source consumable")
        exact(r["completed_before_rejection"], 17, "source fault stage")
        exact(r["recovery_summary_matches"], True, "source recovery mismatch")
        exact(r["recovery_events"], sparse["records"], "source recovery record count")
    for r, key, expected in ((duplicate, "missing_input_rejected_before_output_creation", True),
            (duplicate, "failure_report_not_published", True), (duplicate, "failure_do_not_consume", True),
            (timeout, "aggregate_report_published_on_failure", False),
            (timeout, "recovery_summary_matches", True),
            (recovery, "charging_not_started_after_failure", True),
            (recovery, "final_report_absent_after_failure", True),
            (recovery, "recovery_report_matches_prior_excluding_run_receipt_hashes", True),
            (recovery["charging_fault"], "report_not_started", True),
            (recovery["charging_fault"], "final_report_absent", True)):
        exact(r[key], expected, key)
    exact(timeout["recovery_events"], sparse["records"], "timeout recovery record count")
    exact(duplicate["completed_sources_before_duplicate_rejection"], 17, "duplicate stage")
    exact(propagation["platform"], "Linux", "orchestration platform")
    exact(propagation["stages"], ["source", "nasa_soh", "charging", "report"], "stage order")
    exact(browser["physical_phone_tested"], False, "physical phone scope")
    for field in ("full_g5_acceptance",):
        exact(replay[field], False, "global G5 scope")
    exact(recovery["full_g6_acceptance"], False, "global G6 scope")
    elapsed = timing["elapsed_seconds"]
    need(type(elapsed) in (int, float) and math.isfinite(elapsed) and elapsed > 0, "invalid timing")
    stage_times = timing["stage_wall_seconds"]
    need(set(stage_times) == {"source", "nasa_soh", "charging", "report"}, "timing stages")
    need(all(type(v) in (int, float) and math.isfinite(v) and v >= 0 for v in stage_times.values()), "invalid stage time")
    need(math.isclose(sum(stage_times.values()), elapsed, abs_tol=1e-5, rel_tol=0), "timing accounting")
    return {"status": "retained_receipts_consistent",
            "scope": "declared_linux_archive_scenario_receipt_review_only",
            "source_streams": 18, "source_records": sparse["records"],
            "source_available": sparse["records"] - sparse["unavailable"],
            "charging_runtime_rows": replay["charging_runtime_rows"],
            "nasa_policy_rows": replay["nasa_evaluation_rows"],
            "elapsed_seconds": elapsed, "receipt_files_sha256": hashes,
            "fresh_archive_replay_performed": False, "legacy_windows_009_reattested": False,
            "full_g5_acceptance": False, "full_g6_acceptance": False,
            "independent_ev_validation": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    print(json.dumps(audit(args.root), indent=2, allow_nan=False))
