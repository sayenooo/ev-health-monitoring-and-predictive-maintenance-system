import importlib.util
from pathlib import Path
import numpy as np
import pandas as pd

P=Path(__file__).resolve().parents[1]/"scripts/thermal_crossing_experiment.py"
s=importlib.util.spec_from_file_location("thermal_crossing",P)
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)

def grid():
    temps=[20.,21.,25.,19.,18.]
    d=pd.DataFrame({"asset_id":"A","session_id":"x","time":pd.date_range("2020-01-01",periods=5,freq="10s"),"temp":temps})
    for f in m.FEATURES[1:]:d[f]=1.
    return d
def test_intermediate_crossing_and_at_risk():
    d=m.labels(grid(),24.,30)
    assert d.crossed.iloc[0]==1
    assert not d.eligible_origin.iloc[2]
    assert pd.isna(d.crossed.iloc[2])
def test_missing_and_gap_are_unknown_not_negative():
    d=grid();d.loc[2,"temp"]=np.nan
    assert pd.isna(m.labels(d,24.,30).crossed.iloc[0])
    d=grid().drop(index=2)
    assert pd.isna(m.labels(d,24.,30).crossed.iloc[0])
def test_session_boundary():
    d=grid();d.loc[2:,"session_id"]="y"
    assert pd.isna(m.labels(d,24.,30).crossed.iloc[0])
def test_complete_negative():
    assert m.labels(grid(),30.,30).crossed.iloc[0]==0
def test_calibration_budget():
    y=np.array([0]*19+[1]);p=np.arange(20)/20
    assert (p>=m.alert_cut(y,p)).mean()<=.1
    p=np.ones(20)*.2
    assert (p>=m.alert_cut(y,p)).sum()==0
