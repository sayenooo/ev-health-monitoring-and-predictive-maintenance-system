import importlib.util
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
spec=importlib.util.spec_from_file_location('inverter_context',Path(__file__).resolve().parents[1]/'scripts/evaluate_inverter_context.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
CTX,recent_change,radii=mod.CTX,mod.recent_change,mod.radii

def test_context_resets_and_prefix():
    d=pd.DataFrame({'device_id':['a']*5,'session_id':['s']*4+['t'],'epoch':[0,20,40,120,140],'capture_index':range(5),**{k:[0,0,1,1,1] for k in CTX}})
    assert recent_change(d).context.tolist()==['unknown','stable','changed','unknown','unknown']
    d.loc[d.epoch>40,CTX[0]]=2
    assert recent_change(d).context.tolist()[:3]==['unknown','stable','changed']

def test_sparse_fallback():
    cal=pd.DataFrame({'context':['stable']*20+['changed']*19});test=pd.DataFrame({'context':['stable','changed','unknown']})
    q,g,r=radii(cal,np.r_[np.ones(20),np.full(19,10.)],test)
    assert g=={'stable':1.} and q==10
    np.testing.assert_array_equal(r,[1,10,10])

def test_invalid_residual():
    with pytest.raises(ValueError):radii(pd.DataFrame({'context':['stable']}),[np.nan],pd.DataFrame({'context':['stable']}))
