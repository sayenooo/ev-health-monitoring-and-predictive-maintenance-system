import json
from pathlib import Path
import sys
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from bind_battery_a_blind_handoff import bind,sha
from evaluate_frozen_battery_a import FROZEN
from evaluate_committed_battery_a import evaluate_committed

def fixture():
    t,model,_=FROZEN["brand1"]
    approval="a"*64
    p=json.dumps(dict(schema_version="healthcar.battery_a_frozen_evaluation.v1",
        target="adjudicated_dated_physical_fault_per_ev",horizon_seconds=3600,
        score_kind="raw_positive_class_probability",source_sha256="b"*64,
        review_sha256=approval,preprocessing_sha256="c"*64,profiles={
            "brand1":dict(threshold=t,model_sha256=model,calibration_sha256="d"*64,baseline_sha256="e"*64)
        })).encode()
    i=b"unit_id,group_id\na,brand1\nb,brand1\n"
    x=b"unit_id,group_id,score,baseline_score\na,brand1,.9,.5\nb,brand1,.1,.5\n"
    receipt=json.dumps(bind(p,i,x,approval)).encode()
    return dict(receipt=receipt,plan=p,inventory=i,predictions=x,
        expected_receipt_sha256=sha(receipt),expected_inventory_sha256=sha(i),
        expected_approval_sha256=approval)

def test_valid_commitment_then_outcomes():
    calls=[]
    def loader():
        calls.append(True)
        return b"unit_id,label\na,1\nb,0\n"
    r=evaluate_committed(**fixture(),load_outcomes=loader)
    assert calls==[True] and r["pre_outcome_byte_integrity_checked"]
    assert r["profiles"]["brand1"]["metrics"]["recall"]==1
    assert not r["independent_scientific_acceptance"]
    assert not r["all_declared_profiles_combined_gate"]

@pytest.mark.parametrize("key",["receipt","plan","inventory","predictions","expected_receipt_sha256","expected_inventory_sha256","expected_approval_sha256"])
def test_changed_input_never_opens_outcomes(key):
    args=fixture()
    args[key]+=b" " if isinstance(args[key],bytes) else "0"
    def forbidden():
        pytest.fail("outcomes opened")
    with pytest.raises(ValueError):
        evaluate_committed(**args,load_outcomes=forbidden)

@pytest.mark.parametrize("change",["threshold","review_sha256","score_kind","profiles"])
def test_self_consistent_but_wrong_plan_never_opens_outcomes(change):
    a=fixture();p=json.loads(a["plan"])
    if change=="threshold":p["profiles"]["brand1"]["threshold"]=.5
    elif change=="review_sha256":p["review_sha256"]="f"*64
    elif change=="score_kind":p["score_kind"]="tail_score"
    else:
        t,model,_=FROZEN["brand3"]
        p["profiles"]["brand3"]=dict(threshold=t,model_sha256=model,calibration_sha256="d"*64,baseline_sha256="e"*64)
    a["plan"]=json.dumps(p).encode()
    a["receipt"]=json.dumps(bind(a["plan"],a["inventory"],a["predictions"],a["expected_approval_sha256"])).encode()
    a["expected_receipt_sha256"]=sha(a["receipt"])
    with pytest.raises(ValueError):
        evaluate_committed(**a,load_outcomes=lambda: pytest.fail("outcomes opened"))
