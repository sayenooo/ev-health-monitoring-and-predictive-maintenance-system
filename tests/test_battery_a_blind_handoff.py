import json
from pathlib import Path
import sys
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from bind_battery_a_blind_handoff import bind,verify,sha

PLAN=b"synthetic opaque plan"
INV=b"unit_id,group_id\na,brand1\nb,brand3\n"
PRED=b"unit_id,group_id,score,baseline_score\na,brand1,.9,.5\nb,brand3,,.5\n"
APPROVAL="a"*64

def test_preserve_abstention_without_outcomes():
    r=bind(PLAN,INV,PRED,APPROVAL)
    assert r["units"]==2 and r["abstentions"]==1
    assert not any(r[k] for k in ("outcomes_read","approval_authenticated","chronological_freeze_verified","scientific_acceptance"))

@pytest.mark.parametrize("bad",[
    PRED.replace(b"b,brand3",b"b,brand1"),
    PRED.split(b"b,brand3")[0],
    PRED+b"a,brand1,.8,.5\n",
    PRED.replace(b".9",b"nan"),
    PRED.replace(b".9",b"1.1"),
    PRED.replace(b"baseline_score",b"label"),
])
def test_invalid_predictions(bad):
    with pytest.raises(ValueError): bind(PLAN,INV,bad,APPROVAL)

def test_receipt_matches_exact_bytes():
    raw=json.dumps(bind(PLAN,INV,PRED,APPROVAL)).encode()
    assert verify(raw,PLAN,INV,PRED,sha(raw))["units"]==2

@pytest.mark.parametrize("which",["plan","inventory","predictions","receipt"])
def test_changed_bytes_block(which):
    raw=json.dumps(bind(PLAN,INV,PRED,APPROVAL)).encode()
    inputs={"plan":PLAN,"inventory":INV,"predictions":PRED,"receipt":raw}
    inputs[which]+=b"\n"
    with pytest.raises(ValueError): verify(**inputs,expected_receipt_sha256=sha(raw))

def test_missing_approval():
    with pytest.raises(ValueError): bind(PLAN,INV,PRED,None)
