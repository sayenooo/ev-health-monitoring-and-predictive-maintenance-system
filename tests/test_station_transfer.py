import importlib.util
from pathlib import Path
import numpy as np
spec=importlib.util.spec_from_file_location('station_transfer',Path(__file__).resolve().parents[1]/'scripts/station_transfer.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
holdout,history,NS=m.holdout,m.history,m.NS

def test_holdout_is_order_invariant():
    ids=list(map(str,range(1,93)))
    assert len(holdout(ids))==19 and holdout(ids)==holdout(ids[::-1])

def test_strict_outcome_availability_and_delay():
    t=np.array([60,61,1860,1861])*NS
    e=np.array([60,2000])*NS
    tech=np.array([1,0]);y=tech.copy()
    assert history(t,e,tech,y)['has_history'].tolist()==[0,1,1,1]
    assert history(t,e,tech,y,30)['has_history'].tolist()==[0,0,0,1]

def test_future_outcome_perturbation():
    t=np.array([100,200,300])*NS;e=np.array([10,200,500])*NS;y=np.array([0,1,1]);changed=y.copy();changed[1:]=0
    for delay in (0,30):
        a=history(t,e,y,y,delay);b=history(t,e,changed,changed,delay)
        for k in a:np.testing.assert_array_equal(a[k][:2],b[k][:2])
