import importlib.util
from pathlib import Path
import pandas as pd
import pytest
spec=importlib.util.spec_from_file_location('motor_regime',Path(__file__).resolve().parents[1]/'scripts/evaluate_motor_regime.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)

def fixture():
    d=pd.DataFrame([dict(bearing_id=b,condition_id=r,label=i%2) for i,b in enumerate('abcdefgh') for r in ('r1','r2')]);roles=dict(fit=['a','b'],tuning=['c','d'],calibration=['e','f'],test=['g','h']);return d,roles

def test_joint_holdout():
    d,r=fixture();p=mod.partition(d,r,'r1');assert all(set(p[k].condition_id)=={'r2'} for k in ('fit','tuning','calibration'));assert set(p['test'].condition_id)=={'r1'};assert set(p['test'].bearing_id)=={'g','h'}

def test_leaked_bearing_rejected():
    d,r=fixture();r['fit'].append('g')
    with pytest.raises(ValueError):mod.partition(d,r,'r1')

def test_equal_bearing_weight():
    d=pd.DataFrame(dict(bearing_id=['a','a','a','b'],label=[0,0,0,1]));m=mod.metrics(d,[0,0,0,0]);assert m['tn']==1 and m['fn']==1 and m['recall']==0 and m['macro_f1']==pytest.approx(1/3)
