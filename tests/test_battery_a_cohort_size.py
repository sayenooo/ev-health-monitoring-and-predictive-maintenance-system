"""Prospective sample design: independent numerical reference and boundary checks."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plan_battery_a_cohort_size import design, distribution, report


@pytest.mark.parametrize("n,m,tp,fp,prob", [
    (3,10,4,-1,0.0),
    (30,100,27,4,.140238),
    (60,200,50,11,.501225),
    (100,300,80,19,.822529),
    (150,400,117,28,.961351),
    (200,500,153,36,.987033),
])
def test_exact_binomial_reference(n,m,tp,fp,prob):
    result=design(n,m)
    assert result["confidence_tp_min"] == tp
    assert result["confidence_fp_max"] == fp
    assert result["joint_confidence_power"] == pytest.approx(prob,abs=1e-6)


def test_minimum_point_gate_is_not_confidence_gate():
    result=design(3,10)
    assert result["point_tp_min"] == 3 and result["point_fp_max"] == 1
    assert result["point_joint_probability"] == pytest.approx(.561225,abs=1e-6)
    assert result["joint_confidence_power"] == 0


@pytest.mark.parametrize("n,p",[(0,.5),(501,.5),(True,.5),(5,0),(5,1)])
def test_invalid_domain(n,p):
    with pytest.raises(ValueError):
        distribution(n,p)


def test_planning_only():
    result=report()
    for key in ("auc_ap_power_estimated","real_cohort_admitted","model_scored","original_gates_changed"):
        assert result[key] is False
