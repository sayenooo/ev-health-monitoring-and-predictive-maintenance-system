import importlib.util
from pathlib import Path
import pandas as pd
import pytest
spec=importlib.util.spec_from_file_location('motor_regime',Path(__file__).resolve().parents[1]/'scripts/evaluate_motor_all_regimes.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def sample(seconds, bearing='a', condition='r1'):
    return pd.DataFrame({'source_member':[f'{bearing}-{condition}-{i}' for i in range(len(seconds))], 'bearing_id':bearing, 'condition_id':condition,'label':0,'source_datetime':[(pd.Timestamp('2020-01-01')+pd.Timedelta(seconds=t)).strftime('%d.%m.%Y %H:%M:%S') for t in seconds]})

def test_gap_and_cooldown():
    d=sample([0,10,20,40,80,90]); assert m.notices(d,[1]*6).notice.tolist()==[False,True,False,False,False,True]

def test_isolation():
    d=pd.concat([sample([0,10]),sample([0,10],condition='r2'),sample([0,10],bearing='b')],ignore_index=True);n=m.notices(d,[1]*6);assert n.notice.sum()==3

def test_duplicate_rejected():
    d=sample([0,10]);d.loc[1,'source_member']=d.loc[0,'source_member']
    with pytest.raises(ValueError):m.notices(d,[1,1])
