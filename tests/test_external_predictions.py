import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from evaluate_external_predictions import evaluate, sha, DIGEST_FIELDS, TARGETS


def run(task="battery_a", predictions=None, outcomes=None, groups=("p1",), **overrides):
    plan = dict(schema_version="healthcar.external_evaluation.v1", task=task,
                target=TARGETS[task], horizon_seconds=1800, threshold=.5,
                expected_groups=list(groups), **dict.fromkeys(DIGEST_FIELDS, "a"*64))
    plan.update(overrides)
    p = json.dumps(plan).encode()
    x = (predictions or "unit_id,group_id,score,baseline_score\na,p1,.9,.5\nb,p1,.1,.5\n").encode()
    y = (outcomes or "unit_id,label\na,1\nb,0\n").encode()
    return evaluate(p, x, y, expected_plan_sha256=sha(p), expected_predictions_sha256=sha(x))


@pytest.mark.parametrize("task", ["battery_a", "charging_b"])
def test_perfect_fixture_never_certifies(task):
    r = run(task)
    assert r["numeric_gate"] == "NUMERIC_PASS_ONLY"
    assert r["independent_scientific_acceptance"] is False
    assert r["model_promotion"] is False
    assert r["cohort_independence_verified"] is False
    assert r["overall"]["recall"] == 1
    assert r["overall"]["fpr"] == 0


def test_abstention_kept_in_recall():
    r = run(predictions="unit_id,group_id,score,baseline_score\na,p1,,.5\nb,p1,.1,.5\n")
    assert r["overall"]["recall"] == 0
    assert r["overall"]["fn_including_abstentions"] == 1
    assert r["numeric_gate"] == "INSUFFICIENT_COMPLETE_EVIDENCE"


def test_unknown_is_not_negative():
    r = run(outcomes="unit_id,label\na,unknown\nb,0\n")
    assert r["overall"]["unknown_outcomes"] == 1
    assert r["overall"]["negatives"] == 1
    assert r["overall"]["unknown_outcome_alerts"] == 1
    assert r["numeric_gate"] == "INSUFFICIENT_COMPLETE_EVIDENCE"


def test_missing_baseline_blocks_charging_gate():
    r = run("charging_b", predictions="unit_id,group_id,score,baseline_score\na,p1,.9,\nb,p1,.1,.5\n")
    assert r["numeric_gate"] == "INSUFFICIENT_COMPLETE_EVIDENCE"


def test_battery_gate_per_profile_not_pooled():
    r = run(predictions="unit_id,group_id,score,baseline_score\na,p1,.9,.5\nb,p1,.1,.5\nc,p2,.1,.5\nd,p2,.9,.5\n",
            outcomes="unit_id,label\na,1\nb,0\nc,1\nd,0\n", groups=("p1","p2"))
    assert r["numeric_gate"] == "NUMERIC_FAIL"


def test_charging_baseline_wins():
    r = run("charging_b", predictions="unit_id,group_id,score,baseline_score\na,p1,.4,.9\nb,p1,.6,.1\n")
    assert r["numeric_gate"] == "NUMERIC_FAIL"
    assert r["overall"]["paired_brier_skill"] < 0


@pytest.mark.parametrize("v", ["nan","inf","-0.1","1.1"])
def test_invalid_scores(v):
    with pytest.raises(ValueError):
        run(predictions=f"unit_id,group_id,score,baseline_score\na,p1,{v},.5\nb,p1,.1,.5\n")


@pytest.mark.parametrize("outcomes", ["unit_id,label\na,1\na,0\n",
    "unit_id,label\na,1\n", "unit_id,label\na,1\nb,2\n",
    "unit_id,label\na,1\nb,0\nc,1\n"])
def test_invalid_outcomes(outcomes):
    with pytest.raises(ValueError):
        run(outcomes=outcomes)


def test_missing_group():
    with pytest.raises(ValueError):
        run(groups=("p1", "p2"))


def test_charging_horizon_fixed():
    with pytest.raises(ValueError):
        run("charging_b", horizon_seconds=60)


def test_frozen_hash_mismatch():
    with pytest.raises(ValueError, match="plan digest"):
        evaluate(b"{}", b"", b"", expected_plan_sha256="0"*64,
                 expected_predictions_sha256="0"*64)


def test_prediction_hash_mismatch():
    with pytest.raises(ValueError, match="prediction digest"):
        evaluate(b"{}", b"changed", b"", expected_plan_sha256=sha(b"{}"),
                 expected_predictions_sha256="0"*64)


def test_one_positive_perfect_scores_do_not_satisfy_historical_sample_gate():
    r = run()
    assert r["numeric_gate"] == "NUMERIC_PASS_ONLY"
    assert r["historical_sample_gate"] == "INSUFFICIENT_CLASS_COUNTS"
    assert r["battery_research_gate"] == "BLOCKED_NUMERIC_OR_SAMPLE_EVIDENCE"
    assert not r["independent_scientific_acceptance"]


def test_historical_minimum_applies_per_profile_not_pooled():
    predictions = ["unit_id,group_id,score,baseline_score"]
    labels = ["unit_id,label"]
    for group, positives in [("p1", 3), ("p2", 2)]:
        for i in range(positives + 10):
            uid = f"{group}-{i}"
            y = int(i < positives)
            predictions.append(f"{uid},{group},{.9 if y else .1},.5")
            labels.append(f"{uid},{y}")
    r = run(predictions="\n".join(predictions)+"\n", outcomes="\n".join(labels)+"\n", groups=("p1","p2"))
    assert r["numeric_gate"] == "NUMERIC_PASS_ONLY"
    assert r["historical_sample_gate"] == "INSUFFICIENT_CLASS_COUNTS"
    assert r["battery_research_gate"] == "BLOCKED_NUMERIC_OR_SAMPLE_EVIDENCE"


def test_historical_minimum_met_is_not_scientific_acceptance():
    predictions = ["unit_id,group_id,score,baseline_score"]
    labels = ["unit_id,label"]
    for i in range(13):
        y = int(i < 3)
        predictions.append(f"ev{i},p1,{.9 if y else .1},.5")
        labels.append(f"ev{i},{y}")
    r = run(predictions="\n".join(predictions)+"\n", outcomes="\n".join(labels)+"\n")
    assert r["historical_sample_gate"] == "MINIMUM_COUNTS_MET"
    assert r["battery_research_gate"] == "NUMERIC_AND_MINIMUM_COUNTS_MET_ONLY"
    assert not r["model_promotion"]


def test_charging_sample_gate_not_applicable():
    r = run("charging_b")
    assert r["historical_sample_gate"] is None
    assert r["battery_research_gate"] is None
