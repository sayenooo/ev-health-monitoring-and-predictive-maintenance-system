import json
import math
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from evaluate_frozen_battery_a import FROZEN, evaluate_frozen, sha

def plan(groups):
    return dict(schema_version="healthcar.battery_a_frozen_evaluation.v1",
                target="adjudicated_dated_physical_fault_per_ev", horizon_seconds=3600,
                score_kind="raw_positive_class_probability",
                source_sha256="a"*64, review_sha256="b"*64, preprocessing_sha256="c"*64,
                profiles={g:dict(threshold=FROZEN[g][0],model_sha256=FROZEN[g][1],
                                 calibration_sha256="d"*64,baseline_sha256="e"*64) for g in groups})

def run(p, rows):
    a=json.dumps(p).encode()
    x=("unit_id,group_id,score,baseline_score\n"+"".join(f"{i},{g},{s},.5\n" for i,(g,s,y) in enumerate(rows))).encode()
    y=("unit_id,label\n"+"".join(f"{i},{y}\n" for i,(_,s,y) in enumerate(rows))).encode()
    return evaluate_frozen(a,x,y,expected_plan_sha256=sha(a),expected_predictions_sha256=sha(x))

@pytest.mark.parametrize("g",list(FROZEN))
def test_frozen_strict_ties(g):
    t=FROZEN[g][0]
    r=run(plan([g]),[(g,t,1),(g,t,0),(g,math.nextafter(t,math.inf),1),(g,math.nextafter(t,-math.inf),0)])
    p=r["profiles"][g]
    assert p["metrics"]["tp"]==1 and p["metrics"]["fp"]==0
    assert p["threshold_equal_scores"]==2
    assert not r["independent_scientific_acceptance"]

def test_same_score_different_profile_decisions():
    r=run(plan(["brand1","brand3"]),[("brand1",.45,1),("brand1",.1,0),("brand3",.45,1),("brand3",.1,0)])
    assert r["profiles"]["brand1"]["metrics"]["recall"]==1
    assert r["profiles"]["brand3"]["metrics"]["recall"]==0
    assert r["pooled_ranking_metrics"] is None

@pytest.mark.parametrize("key,value",[("threshold",.5),("model_sha256","0"*64),("calibration_sha256","bad")])
def test_reject_drift(key,value):
    p=plan(["brand1"]);p["profiles"]["brand1"][key]=value
    with pytest.raises(ValueError): run(p,[("brand1",.8,1),("brand1",.1,0)])

def test_brand2_stays_infeasible_even_on_perfect_fixture():
    r=run(plan(["brand2"]),[("brand2",.9,1)]*3+[("brand2",.1,0)]*10)
    p=r["profiles"]["brand2"]
    assert p["numeric_gate"]=="NUMERIC_PASS_ONLY"
    assert p["historical_sample_gate"]=="MINIMUM_COUNTS_MET"
    assert not p["combined_research_gate"] and not r["model_promotion"]

def test_complete_profile_only_numeric_sample_pass():
    r=run(plan(["brand1"]),[("brand1",.9,1)]*3+[("brand1",.1,0)]*10)
    assert r["all_declared_profiles_combined_gate"] and not r["independent_scientific_acceptance"]

def test_abstention_and_unknown_block():
    r=run(plan(["brand1"]),[("brand1","",1),("brand1",.9,"unknown"),("brand1",.1,0)])
    m=r["profiles"]["brand1"]["metrics"]
    assert m["fn_including_abstentions"]==1 and m["unknown_outcomes"]==1
    assert not r["all_declared_profiles_combined_gate"]

def test_missing_profile_and_wrong_score_kind():
    with pytest.raises(ValueError): run(plan(["brand1","brand3"]),[("brand1",.9,1),("brand1",.1,0)])
    p=plan(["brand1"]);p["score_kind"]="calibrated_tail_score"
    with pytest.raises(ValueError): run(p,[("brand1",.9,1),("brand1",.1,0)])

def test_literal_pins_match_receipt():
    p=Path(__file__).resolve().parents[1]/"reports/battery_a_frozen_candidate_20261211/freeze_receipt.json"
    receipt=json.loads(p.read_text())
    assert FROZEN=={v["profile"]:(v["threshold"],v["artifact_sha256"],v["inner_selection_feasible"]) for v in receipt["profiles"]}
