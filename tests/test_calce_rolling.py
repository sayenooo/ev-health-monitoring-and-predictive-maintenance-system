import importlib.util
from pathlib import Path
import numpy as np
import pytest

spec=importlib.util.spec_from_file_location('evaluate_calce_rolling',Path(__file__).resolve().parents[1]/'scripts/evaluate_calce_rolling.py')
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
rolling=mod.rolling

def test_delayed_feedback():
    o=np.arange(1,101);t=o+5;e=np.ones(100)
    a=rolling(o,t,e,7.)
    assert np.all(a[:34]==7.) and np.all(a[34:]==1.)
    e[t>50]=99
    np.testing.assert_array_equal(rolling(o,t,e,7.)[o<=50],a[o<=50])

def test_finite_rank():
    o=np.arange(1,101);t=o+1;e=np.arange(1,101,dtype=float)
    assert rolling(o,t,e,7.)[30]==28

def test_invalid():
    with pytest.raises(ValueError): rolling([1,2],[2,2],[1.,2.],1.)
    with pytest.raises(ValueError): rolling([1,2],[2,3],[1.,np.nan],1.)
