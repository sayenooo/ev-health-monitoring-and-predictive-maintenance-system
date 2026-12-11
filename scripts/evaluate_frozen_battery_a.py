"""Evaluate previously issued raw probabilities against frozen Battery A profile rules.
Does not infer scores, authenticate reviewer claims, or admit any cohort.
"""
import argparse
import csv
import json
import math
from pathlib import Path

from evaluate_external_predictions import (
    need, sha, digest, unique_pairs, reject_constant, read_csv, score,
    metrics, battery_gate, battery_sample_gate, PRED_COLUMNS, LABEL_COLUMNS,
)

# Exact 11 December freeze receipt. Never fit or change thresholds here.
FROZEN = {
    "brand1": (0.3888445620674673, "e9a531caf863b95200e642117033a72dc49958922390d3e6f7fc47bfe95d7e29", True),
    "brand2": (0.5725607390083641, "0e7589ba6b888231096d95fbc726fb7b7e32a5c5ed469e41a1f20a20fb7e05c7", False),
    "brand3": (0.5160063531497074, "7ff12532868c84ea471011547b663eb2addbc45d519a5448eb727f68673f1342", True),
}
FIELDS = {"schema_version", "target", "horizon_seconds", "score_kind",
          "profiles", "source_sha256", "review_sha256", "preprocessing_sha256"}
PROFILE_FIELDS = {"threshold", "model_sha256", "calibration_sha256", "baseline_sha256"}

def read_frozen_plan(plan_raw):
    plan = json.loads(plan_raw, object_pairs_hook=unique_pairs, parse_constant=reject_constant)
    need(isinstance(plan, dict) and set(plan) == FIELDS, "invalid plan")
    need(plan["schema_version"] == "healthcar.battery_a_frozen_evaluation.v1"
         and plan["target"] == "adjudicated_dated_physical_fault_per_ev"
         and plan["score_kind"] == "raw_positive_class_probability", "incompatible score/target")
    need(type(plan["horizon_seconds"]) is int and plan["horizon_seconds"] > 0, "invalid horizon")
    need(all(digest(plan[k]) for k in ("source_sha256","review_sha256","preprocessing_sha256")), "invalid digest")
    profiles = plan["profiles"]
    need(isinstance(profiles, dict) and bool(profiles) and set(profiles) <= set(FROZEN), "unknown profile")
    for name, p in profiles.items():
        threshold, model, _ = FROZEN[name]
        need(isinstance(p, dict) and set(p) == PROFILE_FIELDS, "profile contract")
        need(type(p["threshold"]) is float and p["threshold"] == threshold, "threshold drift")
        need(p["model_sha256"] == model, "model drift")
        need(all(digest(p[k]) for k in ("calibration_sha256","baseline_sha256")), "invalid profile digest")
    return plan

def evaluate_frozen(plan_raw, predictions_raw, outcomes_raw, *,
                    expected_plan_sha256, expected_predictions_sha256):
    need(digest(expected_plan_sha256) and sha(plan_raw) == expected_plan_sha256,
         "frozen plan digest mismatch")
    need(digest(expected_predictions_sha256) and sha(predictions_raw) == expected_predictions_sha256,
         "issued prediction digest mismatch")
    plan = read_frozen_plan(plan_raw)
    profiles = plan["profiles"]
    pred = read_csv(predictions_raw, PRED_COLUMNS)
    labels = read_csv(outcomes_raw, LABEL_COLUMNS)
    need(set(pred) == set(labels), "prediction/outcome inventory mismatch")
    groups = {name: [] for name in profiles}
    for uid, (name, s, b) in pred.items():
        need(name in groups, "unexpected profile")
        label = labels[uid][0]
        need(label in ("0","1","unknown"), "invalid label")
        groups[name].append((None if label == "unknown" else int(label), score(s), score(b)))
    need(all(groups.values()), "missing profile")
    results = {}
    for name, rows in sorted(groups.items()):
        threshold, model, feasible = FROZEN[name]
        # F14 v1 metrics use >=. For finite binary64 values, >= the immediate
        # successor of a threshold is exactly equivalent to > that threshold.
        m = metrics(rows, math.nextafter(threshold, math.inf))
        numeric = battery_gate(m)
        sample = battery_sample_gate(m)
        results[name] = dict(threshold=threshold, decision="raw_score > threshold",
                             threshold_equal_scores=sum(s == threshold for _,s,_ in rows),
                             inner_selection_feasible=feasible, metrics=m,
                             numeric_gate=numeric, historical_sample_gate=sample,
                             combined_research_gate=(numeric == "NUMERIC_PASS_ONLY"
                                                     and sample == "MINIMUM_COUNTS_MET" and feasible))
    return dict(schema_version="healthcar.battery_a_frozen_report.v1",
                plan_sha256=sha(plan_raw), predictions_sha256=sha(predictions_raw),
                outcomes_sha256=sha(outcomes_raw), profiles=results,
                all_declared_profiles_combined_gate=all(p["combined_research_gate"] for p in results.values()),
                pooled_ranking_metrics=None, score_provenance_verified=False,
                cohort_independence_verified=False, chronological_freeze_verified=False,
                independent_scientific_acceptance=False, model_promotion=False)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("plan","predictions","outcomes"):
        p.add_argument("--"+name, type=Path, required=True)
    p.add_argument("--expected-plan-sha256", required=True)
    p.add_argument("--expected-predictions-sha256", required=True)
    a = p.parse_args()
    try:
        report = evaluate_frozen(a.plan.read_bytes(),a.predictions.read_bytes(),a.outcomes.read_bytes(),
            expected_plan_sha256=a.expected_plan_sha256,expected_predictions_sha256=a.expected_predictions_sha256)
    except (OSError,ValueError,TypeError,csv.Error,OverflowError):
        print(json.dumps({"status":"BLOCKED_INVALID_INPUT","independent_scientific_acceptance":False,"model_promotion":False}))
        return 2
    print(json.dumps(report,indent=2,allow_nan=False))
    return 0 if report["all_declared_profiles_combined_gate"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
