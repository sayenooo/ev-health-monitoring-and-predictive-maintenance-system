"""Regression checks using repository role manifests and synthetic time inputs."""
import sys
from pathlib import Path
import pandas as pd
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from audit_nc2023_exposure import verify
from audit_thermal_raw import rebuild,SIG

def test_nc2023_disclosed_roles_and_calibration_reuse():
    r=verify()
    assert r['fresh_eligible']==0
    assert r['historical_brand3']==dict(calibration=35,external_test=65,all_exposed=100)
    for a in r['audits']:
        assert a['outer_partitions']==15
        if a['inner_partitions']:
            assert a['inner_partitions']==45
            assert sum(x['outer_cal_fold_members_reused'] for x in a['calibration_reuse'].values())==417
            assert sum(x['inner_role_instances'] for x in a['calibration_reuse'].values())==1251

def test_thermal_stale_and_future_signals_are_not_used():
    t=pd.Timestamp('2020-01-01')
    rows=[dict(time=t+pd.Timedelta(seconds=x),value_id=1269,value=20.) for x in (0,10,20)]
    for sid in SIG:
        if sid!=1269:
            rows.append(dict(time=t+pd.Timedelta(seconds=1),value_id=sid,value=10.))
    g=rebuild(pd.DataFrame(rows),'CUP2')
    assert len(g)==3
    assert pd.isna(g.iloc[0].speed)
    assert pd.isna(g.iloc[1].speed)
    assert g.iloc[1].stator==10.
    assert pd.isna(g.iloc[2].stator)
    assert g.iloc[2].ambient==10.
