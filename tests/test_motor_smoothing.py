import importlib.util
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

spec=importlib.util.spec_from_file_location('motor_smoothing',Path(__file__).resolve().parents[1]/'scripts/evaluate_motor_smoothing.py')
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
features, radius, CANDIDATES = mod.features, mod.radius, mod.CANDIDATES

def test_causal_prefix():
    g=pd.DataFrame({'elapsed_s':np.arange(100)*10.,'horizontal_centered_rms':np.linspace(.1,2,100)})
    a=features(g); b=g.copy(); b.loc[b.elapsed_s>500,'horizontal_centered_rms']*=10
    np.testing.assert_allclose(a.loc[:50,list(CANDIDATES)],features(b).loc[:50,list(CANDIDATES)],rtol=0,atol=0,equal_nan=True)

def test_gap_and_invalid():
    g=pd.DataFrame({'elapsed_s':np.r_[np.arange(6)*10.,np.arange(8,15)*10.],'horizontal_centered_rms':1.})
    f=features(g); assert f.valid.iloc[5] and not f.valid.iloc[6:11].any() and f.valid.iloc[11]
    g.loc[1,'horizontal_centered_rms']=0
    with pytest.raises(ValueError): features(g)

def test_rank():
    assert radius(np.arange(1,31))==28
    with pytest.raises(ValueError): radius([1.])
