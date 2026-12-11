from pathlib import Path
import sys
import numpy as np
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import nc2023_shared_conditional_response as m

def window():
    a=np.zeros((128,8))
    a[:,1]=-20
    a[:,2]=np.linspace(40,60,128)
    a[:,3]=np.linspace(3.8,3.95,128)
    a[:,4]=a[:,3]-.02
    a[:,5]=np.linspace(25,27,128)
    a[:,6]=a[:,5]-1
    a[:,7]=np.arange(128)*10
    return a

def test_ambiguous_volt_not_used():
    a=window()
    x,y=m.window(a)
    b=a.copy()
    b[:,0]=12345
    xx,yy=m.window(b)
    np.testing.assert_array_equal(x,xx)
    np.testing.assert_array_equal(y,yy)
    np.testing.assert_allclose(y,[.15,2,.02,1])

def test_inverted_extrema_and_bad_clock_rejected():
    a=window()
    a[3,3]=0
    assert m.window(a) is None
    a=window()
    a[2,7]=0
    assert m.window(a) is None

@pytest.mark.parametrize("method",["constant","ridge"])
def test_nonfit_inputs_do_not_change_fit_scores(method):
    rng=np.random.default_rng(42)
    X=rng.normal(size=(12,9))
    Y=rng.normal(size=(12,4))
    ids=np.repeat(np.arange(4),3)
    s=m.fit_scores(X,Y,ids,{0,1},method)
    X[6:]+=500
    Y[6:]+=500
    ss=m.fit_scores(X,Y,ids,{0,1},method)
    np.testing.assert_allclose(s[:6],ss[:6])

def test_missing_vehicle_refused():
    with pytest.raises(ValueError):
        m.aggregate(np.array([1]),np.array([.1]),[1,2])
