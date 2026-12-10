import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from evaluate_external_predictions import DIGEST_FIELDS, TARGETS, sha
from report_external_scientific_review import review, wilson


def fixture(task, n=10, unknown=False, weak=False):
    groups = [f"g{i}" for i in range(n)]
    plan = dict(schema_version="healthcar.external_evaluation.v1", task=task,
                target=TARGETS[task], horizon_seconds=1800, threshold=.5,
                expected_groups=groups, **dict.fromkeys(DIGEST_FIELDS, "a"*64))
    p = json.dumps(plan).encode()
    x = ["unit_id,group_id,score,baseline_score"]
    y = ["unit_id,label"]
    for i, g in enumerate(groups):
        a, b = (.1, .9) if weak else (.9, .1)
        x.extend([f"u{i}a,{g},{a},.5", f"u{i}b,{g},{b},.5"])
        y.extend([f"u{i}a,{'unknown' if unknown and i == 0 else '1'}", f"u{i}b,0"])
    x, y = ("\n".join(v).encode() for v in (x,y))
    return review(p,x,y,expected_plan_sha256=sha(p),expected_predictions_sha256=sha(x))


def test_wilson_small_n_not_certainty():
    lo, hi = wilson(1,1)
    assert lo == pytest.approx(.2065493)
    assert hi == pytest.approx(1)
    assert wilson(0,0) is None


@pytest.mark.parametrize("s,n", [(2,1),(-1,2),(0,-1),(True,1)])
def test_invalid_wilson(s,n):
    with pytest.raises(ValueError):
        wilson(s,n)


def test_perfect_battery_not_scientific_acceptance():
    r = fixture("battery_a", 2)
    assert r["numeric_evaluation"]["numeric_gate"] == "NUMERIC_PASS_ONLY"
    assert r["independent_scientific_acceptance"] is False
    assert r["model_promotion"] is False
    assert r["full_g5_acceptance"] is False
    assert r["full_g6_acceptance"] is False
    assert all(not g["rate_bounds_support_thresholds"] for g in r["uncertainty"]["profiles"])


def test_battery_unknown_not_silent_pass():
    r = fixture("battery_a",2,unknown=True)
    assert r["numeric_evaluation"]["numeric_gate"] == "INSUFFICIENT_COMPLETE_EVIDENCE"
    assert r["uncertainty"]["overall_descriptive"]["rate_bounds_support_thresholds"] is None


def test_station_bootstrap_reproducible():
    a = fixture("charging_b")
    b = fixture("charging_b")
    assert a == b
    u = a["uncertainty"]
    assert u["status"] == "DESCRIPTIVE_INTERVAL_ONLY"
    assert u["valid_replicates"] == 2000
    assert u["interval_95"] == pytest.approx([.96,.96])
    assert u["lower_bound_supports_5_percent"] is True
    assert a["independent_scientific_acceptance"] is False


def test_negative_result_preserved():
    r = fixture("charging_b",weak=True)
    assert r["numeric_evaluation"]["numeric_gate"] == "NUMERIC_FAIL"
    assert r["uncertainty"]["interval_95"] == pytest.approx([-2.24,-2.24])
    assert r["uncertainty"]["lower_bound_supports_5_percent"] is False


@pytest.mark.parametrize("n,unknown,reason", [
    (9,False,"TOO_FEW_STATION_CLUSTERS"),
    (10,True,"INCOMPLETE_OR_DEGENERATE_EVIDENCE"),
])
def test_no_interval_when_evidence_insufficient(n,unknown,reason):
    u = fixture("charging_b",n,unknown)["uncertainty"]
    assert u["status"] == "NOT_COMPUTED"
    assert u["interval_95"] is None
    assert u["reason"] == reason
