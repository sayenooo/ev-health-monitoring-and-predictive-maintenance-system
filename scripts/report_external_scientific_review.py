"""Descriptive uncertainty and fail-closed review of frozen external scores.

No source admission, chronology proof, model provenance verification or field
acceptance is performed here. Reports must remain local.
"""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np

from evaluate_external_predictions import evaluate, need

BOOTSTRAP_REPLICATES = 2000
BOOTSTRAP_SEED = 20261210
MIN_STATION_CLUSTERS = 10
Z95 = 1.959963984540054


def wilson(successes, n):
    need(type(successes) is int and type(n) is int and 0 <= successes <= n,
         "invalid binomial counts")
    if n == 0:
        return None
    p = successes / n
    z2 = Z95 ** 2
    den = 1 + z2 / n
    center = (p + z2 / (2*n)) / den
    half = Z95 * math.sqrt(p*(1-p)/n + z2/(4*n*n)) / den
    return [max(0., center-half), min(1., center+half)]


def battery_uncertainty(m):
    recall = wilson(m["tp"], m["positives"])
    fpr = wilson(m["fp"], m["negatives"])
    precision = wilson(m["tp"], m["tp"]+m["fp"])
    return {
        "method": "pointwise_95_percent_wilson_assuming_independent_ev_units",
        "recall_interval": recall, "fpr_interval": fpr,
        "precision_interval": precision,
        "rate_bounds_support_thresholds": (
            recall[0] >= .70 and fpr[1] <= .10
            if recall is not None and fpr is not None and
            m["units"] == m["labeled"] == m["scored_labeled"] else None
        ),
        "auc_ap_intervals_computed": False,
        "simultaneous_coverage_claimed": False,
    }


def station_uncertainty(groups, overall):
    """Paired session-weighted Brier skill, resampling whole station clusters.

    Requires complete paired outcomes/scores. At least ten station clusters is
    a descriptive reporting floor, not a power or independence guarantee.
    """
    k = len(groups)
    result = {
        "method": "paired_station_cluster_percentile_bootstrap",
        "estimand": "session_weighted_brier_skill",
        "station_clusters": k,
        "minimum_station_clusters": MIN_STATION_CLUSTERS,
        "requested_replicates": BOOTSTRAP_REPLICATES,
        "seed": BOOTSTRAP_SEED,
        "valid_replicates": 0,
        "interval_95": None,
        "lower_bound_supports_5_percent": None,
        "status": "NOT_COMPUTED",
    }
    if k < MIN_STATION_CLUSTERS:
        result["reason"] = "TOO_FEW_STATION_CLUSTERS"
        return result
    if not (overall["units"] == overall["labeled"] == overall["paired_labeled"]
            and overall["positives"] > 0 and overall["negatives"] > 0
            and overall["paired_brier_skill"] is not None):
        result["reason"] = "INCOMPLETE_OR_DEGENERATE_EVIDENCE"
        return result
    a = np.array([[g["metrics"]["paired_brier"] * g["metrics"]["paired_labeled"],
                   g["metrics"]["paired_baseline_brier"] * g["metrics"]["paired_labeled"]]
                  for g in groups], dtype=float)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    samples = []
    # Bounded memory even for many clusters; no resampling individual sessions.
    for _ in range(BOOTSTRAP_REPLICATES):
        indices = rng.integers(0, k, size=k)
        candidate, baseline = a[indices].sum(axis=0)
        if baseline > 0:
            value = 1.0 - candidate / baseline
            if math.isfinite(value):
                samples.append(value)
    result["valid_replicates"] = len(samples)
    if len(samples) < .95 * BOOTSTRAP_REPLICATES:
        result["reason"] = "TOO_MANY_DEGENERATE_REPLICATES"
        return result
    lower, upper = map(float, np.quantile(samples, [.025, .975]))
    result.update(status="DESCRIPTIVE_INTERVAL_ONLY", interval_95=[lower, upper],
                  lower_bound_supports_5_percent=lower >= .05)
    return result


def review(plan_raw, predictions_raw, outcomes_raw, **hashes):
    report = evaluate(plan_raw, predictions_raw, outcomes_raw, **hashes)
    if report["task"] == "battery_a":
        uncertainty = {
            "overall_descriptive": battery_uncertainty(report["overall"]),
            "profiles": [
                {"group_sha256": g["group_sha256"], **battery_uncertainty(g["metrics"])}
                for g in report["groups"]
            ],
        }
    else:
        uncertainty = station_uncertainty(report["groups"], report["overall"])
    return {
        "schema_version": "healthcar.external_scientific_review.v1",
        "status": "REQUIRES_INDEPENDENT_SCIENTIFIC_REVIEW",
        "numeric_evaluation": report,
        "uncertainty": uncertainty,
        "unresolved_evidence": [
            "authorized_source_and_identity_independence",
            "independently_adjudicated_outcomes_and_label_clocks",
            "verified_artifacts_inference_and_feature_contract",
            "independently_witnessed_freeze_before_outcome_access",
            "representative_sampling_and_dependence_assumptions",
            "independent_scientific_review",
        ],
        "full_g5_acceptance": False,
        "full_g6_acceptance": False,
        "independent_scientific_acceptance": False,
        "model_promotion": False,
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("plan", "predictions", "outcomes"):
        p.add_argument("--"+name, type=Path, required=True)
    p.add_argument("--expected-plan-sha256", required=True)
    p.add_argument("--expected-predictions-sha256", required=True)
    a = p.parse_args(argv)
    try:
        result = review(a.plan.read_bytes(), a.predictions.read_bytes(), a.outcomes.read_bytes(),
                        expected_plan_sha256=a.expected_plan_sha256,
                        expected_predictions_sha256=a.expected_predictions_sha256)
    except (OSError, ValueError, TypeError, csv.Error, OverflowError):
        print(json.dumps({"status": "BLOCKED_INVALID_INPUT",
                          "independent_scientific_acceptance": False, "model_promotion": False}))
        return 2
    print(json.dumps(result, indent=2, allow_nan=False))
    # Exit zero means report generated, never scientific acceptance.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
