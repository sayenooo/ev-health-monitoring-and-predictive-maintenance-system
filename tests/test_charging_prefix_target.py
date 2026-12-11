import importlib.util
from datetime import datetime, timedelta, timezone
from pathlib import Path
import pytest

P = Path(__file__).resolve().parents[1]/"components/charging/scripts/charging_prefix_target.py"
spec = importlib.util.spec_from_file_location("charging_prefix_target", P)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
START = datetime(2026,1,1,tzinfo=timezone.utc)
def t(minutes): return START+timedelta(minutes=minutes)
def end(minute, flag="is_EV_fault", report=None):
    return dict(session_id="a",start=START,end=t(minute),
                reported_at=t(minute if report is None else report),
                **{f:int(f==flag) for f in m.FLAGS})
def score(completion=None, active=True, landmark=5, watermark=30, cutoff=60):
    return m.target_at_landmark("a",START,t(landmark),active,completion,
        None if watermark is None else t(watermark),t(cutoff))

@pytest.mark.parametrize("landmark",[5,10,15])
def test_fixed_horizon(landmark):
    r=score(end(30),landmark=landmark)
    assert r["target"]==1 and r["horizon_s"]==(30-landmark)*60
    assert score(end(31),landmark=landmark)["target"]==0

@pytest.mark.parametrize("flag",m.FLAGS)
def test_code_mapping(flag):
    assert score(end(20,flag))["target"]==int(flag in m.TECHNICAL)

def test_active_confirmation_and_boundary():
    assert score(end(20),active=False)["target"] is None
    assert score(end(5))["status"]=="ineligible"
    assert score(end(4))["status"]=="ineligible"

def test_unknown_is_never_negative():
    assert score(watermark=None)["target"] is None
    assert score(watermark=29)["target"] is None
    assert score(end(40),watermark=None)["target"] is None
    assert score(end(20,report=61))["target"] is None
    assert score(cutoff=25,watermark=25)["target"] is None
    assert score()["target"]==0

def test_ambiguous_flags():
    a=end(20);a["is_user_stop"]=1
    assert score(a)["target"] is None
    a=end(20);del a["is_user_stop"]
    assert score(a)["target"] is None

def test_identity_and_time_validation():
    a=end(20);a["session_id"]="b"
    with pytest.raises(ValueError): score(a)
    with pytest.raises(ValueError): score(end(20,report=19))
    with pytest.raises(ValueError): score(landmark=6)
    with pytest.raises(ValueError): score(cutoff=25,watermark=30)
    with pytest.raises(ValueError): m.target_at_landmark("a",START.replace(tzinfo=None),t(5),True,None,t(30),t(60))
