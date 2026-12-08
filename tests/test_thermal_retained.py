import importlib.util
from datetime import datetime,timedelta
from pathlib import Path
import pytest

path=Path(__file__).with_name('evaluate_thermal_retained.py')
if not path.exists():path=Path(__file__).resolve().parents[1]/'scripts/evaluate_thermal_retained.py'
spec=importlib.util.spec_from_file_location('thermal_retained',path)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def records(h=30):
    t=datetime(2022,1,1)
    return [(t+timedelta(seconds=i*10),t+timedelta(seconds=i*10+h),20.,5.) for i in range(100)]

def test_matured_rank_and_missing_feedback():
    rs=records();obs={r[1]:21. for r in rs}
    r=m.rolling(rs,obs)
    assert r[:32]==[5.]*32 and r[32:]==[1.]*68
    del obs[rs[0][1]]
    r=m.rolling(rs,obs)
    assert r[:33]==[5.]*33 and r[33:]==[1.]*67

def test_future_observation_invariance():
    rs=records();obs={r[1]:20.+i/100 for i,r in enumerate(rs)}
    cut=rs[50][0];alt={t:v+100 if t>cut else v for t,v in obs.items()}
    assert m.rolling(rs,obs)[:51]==m.rolling(rs,alt)[:51]
    assert m.rolling(rs,obs)[-1]!=m.rolling(rs,alt)[-1]

def test_no_history_shared_across_calls():
    rs=records();obs={r[1]:21. for r in rs}
    assert m.rolling(rs,obs)[-1]==1.
    assert m.rolling(rs[:10],obs)==[5.]*10

def test_bad_forecast_and_clock():
    rs=records();
    with pytest.raises(ValueError): m.rolling([rs[0],rs[0]],{})
    with pytest.raises(ValueError): m.rolling([(rs[0][0],rs[0][1],float('nan'),1.)],{})
    with pytest.raises(ValueError): m.ts('2022-01-01T00:00:00+09:00')
