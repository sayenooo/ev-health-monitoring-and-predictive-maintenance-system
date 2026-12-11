"""Evaluate already-issued external scores; not an inference or admission tool.

All data stay local. SHA-256 checks bind bytes but cannot prove when a freeze
occurred, that the model produced the scores, or that the cohort is independent.
"""
import argparse
import csv
import hashlib
import io
import json
import math
import re
from pathlib import Path

from sklearn.metrics import average_precision_score, roc_auc_score

PRED_COLUMNS = ["unit_id", "group_id", "score", "baseline_score"]
LABEL_COLUMNS = ["unit_id", "label"]
DIGEST_FIELDS = ("model_sha256", "baseline_sha256", "preprocessing_sha256",
                 "calibration_sha256", "source_sha256", "review_sha256")
TARGETS = {"battery_a": "adjudicated_dated_physical_fault_per_ev",
           "charging_b": "technical_termination_within_30min"}
MAX_ROWS = 2_000_000


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def unique_pairs(pairs):
    d = {}
    for k, v in pairs:
        need(k not in d, "duplicate JSON key")
        d[k] = v
    return d


def reject_constant(value):
    raise ValueError("nonfinite JSON constant")


def read_plan(raw):
    p = json.loads(raw, object_pairs_hook=unique_pairs, parse_constant=reject_constant)
    need(isinstance(p, dict) and set(p) == {
        "schema_version", "task", "target", "horizon_seconds", "threshold",
        "expected_groups", *DIGEST_FIELDS}, "invalid frozen plan fields")
    need(p["schema_version"] == "healthcar.external_evaluation.v1", "invalid schema")
    need(isinstance(p["task"], str) and p["task"] in TARGETS, "unknown task")
    need(p["target"] == TARGETS[p["task"]], "target mismatch")
    need(type(p["horizon_seconds"]) is int and p["horizon_seconds"] > 0,
         "positive frozen horizon required")
    if p["task"] == "charging_b":
        need(p["horizon_seconds"] == 1800, "Charging B horizon is fixed to 30 minutes")
    need(type(p["threshold"]) in (int, float) and 0 <= p["threshold"] <= 1,
         "invalid threshold")
    g = p["expected_groups"]
    need(isinstance(g, list) and len(g) > 0 and all(valid_id(x) for x in g)
         and len(set(g)) == len(g), "invalid group inventory")
    need(all(digest(p[k]) for k in DIGEST_FIELDS), "invalid artifact digest")
    return p


def valid_id(v):
    return isinstance(v, str) and re.fullmatch(r"[A-Za-z0-9_.:-]{1,128}", v) is not None


def read_csv(raw, columns):
    reader = csv.reader(io.StringIO(raw.decode("utf-8"), newline=""), strict=True)
    need(next(reader, None) == columns, "CSV header mismatch")
    rows = {}
    for row in reader:
        need(len(row) == len(columns), "CSV field count mismatch")
        key = row[0]
        need(valid_id(key) and key not in rows, "invalid or duplicate unit ID")
        need(len(rows) < MAX_ROWS, "row limit exceeded")
        rows[key] = row[1:]
    need(bool(rows), "empty input")
    return rows


def score(v):
    if v == "":
        return None
    x = float(v)
    need(math.isfinite(x) and 0 <= x <= 1, "score outside [0,1]")
    return x


def ratio(a, b):
    return a / b if b else None


def metrics(rows, threshold):
    # rows: (label or None, candidate score or None, baseline or None)
    known = [(y, s, b) for y, s, b in rows if y is not None]
    pos = sum(y for y, _, _ in known)
    neg = len(known) - pos
    available = [(y, s) for y, s, _ in known if s is not None]
    paired = [(y, s, b) for y, s, b in known if s is not None and b is not None]
    tp = sum(y == 1 and s is not None and s >= threshold for y, s, _ in known)
    fp = sum(y == 0 and s is not None and s >= threshold for y, s, _ in known)
    alerts = sum(s is not None and s >= threshold for _, s, _ in rows)
    unknown_alerts = sum(y is None and s is not None and s >= threshold for y, s, _ in rows)
    ys = [y for y, _ in available]
    ss = [s for _, s in available]
    both = len(set(ys)) == 2
    brier = ratio(sum((s-y)**2 for y, s, _ in paired), len(paired))
    baseline = ratio(sum((b-y)**2 for y, _, b in paired), len(paired))
    skill = (1 - brier / baseline) if baseline is not None and baseline > 0 else None
    return dict(
        units=len(rows), labeled=len(known), unknown_outcomes=len(rows)-len(known),
        positives=pos, negatives=neg, scored_labeled=len(available),
        paired_labeled=len(paired), abstentions=sum(s is None for _, s, _ in rows),
        label_coverage=ratio(len(known), len(rows)),
        score_coverage=ratio(sum(s is not None for _, s, _ in rows), len(rows)),
        tp=tp, fp=fp, fn_including_abstentions=pos-tp,
        missed_negative_count=neg-fp, alerts=alerts, unknown_outcome_alerts=unknown_alerts,
        precision=ratio(tp, tp+fp), recall=ratio(tp, pos), fpr=ratio(fp, neg),
        alert_fraction=ratio(alerts, len(rows)), prevalence=ratio(pos, len(known)),
        roc_auc=float(roc_auc_score(ys, ss)) if both else None,
        average_precision=float(average_precision_score(ys, ss)) if both else None,
        paired_brier=brier, paired_baseline_brier=baseline, paired_brier_skill=skill,
    )


def battery_gate(m):
    # Conservative: no numeric pass if outcomes or candidate scores are missing.
    if not (m["units"] == m["labeled"] == m["scored_labeled"]
            and m["positives"] > 0 and m["negatives"] > 0):
        return "INSUFFICIENT_COMPLETE_EVIDENCE"
    return ("NUMERIC_PASS_ONLY" if
            m["roc_auc"] >= .75 and m["recall"] >= .70 and m["fpr"] <= .10
            and m["average_precision"] > m["prevalence"] else "NUMERIC_FAIL")


def battery_sample_gate(m):
    """Historical 20 October minimum, reported separately from F14 v1 numeric gate."""
    return ("MINIMUM_COUNTS_MET" if m["positives"] >= 3 and m["negatives"] >= 10
            else "INSUFFICIENT_CLASS_COUNTS")


def charging_gate(m):
    if not (m["units"] == m["labeled"] == m["paired_labeled"]
            and m["positives"] > 0 and m["negatives"] > 0
            and m["paired_brier_skill"] is not None):
        return "INSUFFICIENT_COMPLETE_EVIDENCE"
    return "NUMERIC_PASS_ONLY" if m["paired_brier_skill"] >= .05 else "NUMERIC_FAIL"


def evaluate(plan_raw, predictions_raw, outcomes_raw, *, expected_plan_sha256,
             expected_predictions_sha256):
    need(digest(expected_plan_sha256) and sha(plan_raw) == expected_plan_sha256,
         "frozen plan digest mismatch")
    need(digest(expected_predictions_sha256) and sha(predictions_raw) == expected_predictions_sha256,
         "issued prediction digest mismatch")
    plan = read_plan(plan_raw)
    pred = read_csv(predictions_raw, PRED_COLUMNS)
    labels = read_csv(outcomes_raw, LABEL_COLUMNS)
    need(set(pred) == set(labels), "prediction/outcome inventory mismatch")
    groups = {g: [] for g in plan["expected_groups"]}
    all_rows = []
    for uid, (group, p, b) in pred.items():
        need(group in groups, "unexpected group")
        label = labels[uid][0]
        need(label in ("0", "1", "unknown"), "invalid outcome; use explicit unknown")
        row = (None if label == "unknown" else int(label), score(p), score(b))
        groups[group].append(row)
        all_rows.append(row)
    need(all(groups.values()), "expected group missing")
    threshold = plan["threshold"]
    overall = metrics(all_rows, threshold)
    per_group = []
    for g, rows in sorted(groups.items()):
        m = metrics(rows, threshold)
        # Output group identifiers are hashed; report still remains local.
        per_group.append(dict(group_sha256=sha(g.encode()), metrics=m,
                              numeric_gate=battery_gate(m) if plan["task"] == "battery_a" else None,
                              historical_sample_gate=battery_sample_gate(m) if plan["task"] == "battery_a" else None))
    if plan["task"] == "battery_a":
        gates = [g["numeric_gate"] for g in per_group]
        gate = ("NUMERIC_FAIL" if "NUMERIC_FAIL" in gates else
                "INSUFFICIENT_COMPLETE_EVIDENCE" if "INSUFFICIENT_COMPLETE_EVIDENCE" in gates
                else "NUMERIC_PASS_ONLY")
    else:
        gate = charging_gate(overall)
    sample_gate = (("MINIMUM_COUNTS_MET" if all(g["historical_sample_gate"] == "MINIMUM_COUNTS_MET" for g in per_group)
                    else "INSUFFICIENT_CLASS_COUNTS") if plan["task"] == "battery_a" else None)
    battery_research_gate = (("NUMERIC_AND_MINIMUM_COUNTS_MET_ONLY" if gate == "NUMERIC_PASS_ONLY" and sample_gate == "MINIMUM_COUNTS_MET"
                              else "BLOCKED_NUMERIC_OR_SAMPLE_EVIDENCE") if plan["task"] == "battery_a" else None)
    return dict(schema_version="healthcar.external_scores_report.v1",
                task=plan["task"], target=plan["target"], horizon_seconds=plan["horizon_seconds"],
                threshold=threshold, plan_sha256=expected_plan_sha256,
                predictions_sha256=expected_predictions_sha256, outcomes_sha256=sha(outcomes_raw),
                numeric_gate=gate, historical_sample_gate=sample_gate,
                battery_research_gate=battery_research_gate, overall=overall, groups=per_group,
                score_provenance_verified=False, cohort_independence_verified=False,
                chronological_freeze_verified=False, independent_scientific_acceptance=False,
                model_promotion=False)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("plan", "predictions", "outcomes"):
        p.add_argument("--"+name, type=Path, required=True)
    p.add_argument("--expected-plan-sha256", required=True)
    p.add_argument("--expected-predictions-sha256", required=True)
    a = p.parse_args(argv)
    try:
        result = evaluate(a.plan.read_bytes(), a.predictions.read_bytes(), a.outcomes.read_bytes(),
                          expected_plan_sha256=a.expected_plan_sha256,
                          expected_predictions_sha256=a.expected_predictions_sha256)
    except (OSError, ValueError, TypeError, csv.Error, OverflowError):
        print(json.dumps({"status": "BLOCKED_INVALID_INPUT",
                          "independent_scientific_acceptance": False, "model_promotion": False}))
        return 2
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0 if result["numeric_gate"] == "NUMERIC_PASS_ONLY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
