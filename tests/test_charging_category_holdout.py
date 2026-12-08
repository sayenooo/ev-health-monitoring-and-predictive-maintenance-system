import importlib.util
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
p=Path(__file__).with_name('charging_category_holdout.py')
if not p.exists():p=Path(__file__).resolve().parents[1]/'scripts/charging_category_holdout.py'
s=importlib.util.spec_from_file_location('charging_category_holdout',p)
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)

def test_category_and_fold_exclusion():
    d=pd.DataFrame([dict(fold=i,category=c) for i in range(4) for c in ('A','B')]);tr,va,ca,te=m.split(d,'A',0)
    assert [x.fold.item() for x in (tr,va,ca,te)]==[3,1,2,0]
    assert [x.category.item() for x in (tr,va,ca,te)]==['B','B','B','A']

def test_macro_equal_trial_weight_with_series():
    d=pd.DataFrame(dict(truth=[0.,0.,0.,4.],trial_id=['a','a','a','b'],current=[0.,0.,0.,0.]));assert m.macro(d,d.current)==2.

def test_future_perturbation_and_q90():
    t=np.arange(30)/10;g=pd.DataFrame(dict(time_s=t,current=t,voltage=400.,current_source=t));a=m.samples(g);b=g.copy();b.loc[b.time_s>1.5,'current']+=50;b=m.samples(b)
    np.testing.assert_allclose(a.loc[a.time_s<1.5,m.F],b.loc[b.time_s<1.5,m.F]);assert m.q90(np.arange(1,31))==28
