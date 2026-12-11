import importlib.util
from datetime import datetime, timedelta, timezone
from pathlib import Path
import pytest

P=Path(__file__).resolve().parents[1]/"components/charging/scripts/charging_prefix_features.py"
spec=importlib.util.spec_from_file_location("charging_prefix_features",P)
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
build=module.build_prefix
START=datetime(2026,1,1,tzinfo=timezone.utc)
ISSUE=START+timedelta(minutes=5)

def row(minute, **kw):
    t=START+timedelta(minutes=minute)
    return dict(session_id="a",measured_at=t,received_at=t,current_a=15.,
                voltage_v=350.,power_kw=5.25,soc_pct=25.+minute,**kw)

def good():return [row(i) for i in range(6)]
def result(rows=None, active=True):
    return build("a",START,ISSUE,active,good() if rows is None else rows)

def test_valid_prefix_no_probability():
    z=result()
    assert z["status"]=="features_only_no_validated_model"
    assert z["probability"] is None and z["remaining_horizon_s"]==1500
    assert z["features"]["soc_pct_delta"]==5 and z["features"]["sample_count"]==6

def test_future_and_delayed_values_cannot_change_features():
    late=row(4);late["received_at"]=ISSUE+timedelta(seconds=1);late["current_a"]=999.
    future=row(6);future["current_a"]=999.
    assert result(good()+[late,future])==result()

def test_unrelated_session_and_outcome_fields_ignored():
    other=row(2);other["session_id"]="b";other["current_a"]=999.
    changed=good()
    for r in changed:r["target30"]=1;r["end_cause"]="arbitrary future outcome"
    assert result(changed+[other])==result()

def test_missing_active_confirmation_and_stale():
    assert result(active=False)["features"] is None
    assert result(good()[:3])["reason"]=="stale_prefix"

def test_gap_and_missing_value():
    assert result([row(0),row(4),row(5)])["reason"]=="prefix_gap"
    a=good();a[2]["power_kw"]=None
    assert result(a)["reason"]=="missing_or_nonfinite_power_kw"

def test_nonfinite_invalid_soc():
    a=good();a[2]["current_a"]=float("nan")
    assert result(a)["probability"] is None
    a=good();a[2]["soc_pct"]=101.
    assert result(a)["reason"]=="invalid_soc"

def test_duplicate_and_invalid_clock_fail_closed():
    with pytest.raises(ValueError):result(good()+[row(2)])
    a=good();a[2]["received_at"]=START
    with pytest.raises(ValueError):result(a)
    with pytest.raises(ValueError):build("a",START,ISSUE+timedelta(seconds=1),True,good())
    with pytest.raises(ValueError):build("a",START.replace(tzinfo=None),ISSUE,True,good())
