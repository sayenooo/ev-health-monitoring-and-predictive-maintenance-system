import importlib.util
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import screen_evbattery_rounded_tolerance as m

def trace():
    rng = np.random.default_rng(17)
    return np.column_stack((rng.normal(-20, 3,128), np.linspace(40,60,128),
        np.linspace(3.8,3.95,128), np.linspace(3.78,3.93,128),
        np.full(128,25.),np.full(128,23.)))

def test_storage_resolution_and_shift():
    a=trace()
    b=a+np.array([.1,.1,.0005,-.0005,0,0])
    assert m.tolerance(a,b)
    b=a.copy()
    b[:,2]+=.02
    assert not m.tolerance(a,b)
    shifted=np.vstack((a[8:],a[-8:]))
    assert m.tolerance(a,shifted)

def test_excluded_clock_and_voltage():
    a=np.column_stack((np.ones(128),trace(),np.arange(128)))
    b=a.copy()
    b[:,0]+=10
    b[:,7]+=500
    assert list(m.rounded_keys(a))==list(m.rounded_keys(b))

def test_ambiguous_key_never_votes():
    idx={}
    m.add_owner(idx,b"a",1)
    m.add_owner(idx,b"a",2)
    m.add_owner(idx,b"a",1)
    assert idx[b"a"]==-1
    assert not m.rounded_votes({"index":idx},{"index":{b"a":3}})

def test_mutual_unique_dominant_pairs():
    assert m.mutual_strong({(1,2):20,(1,3):5,(4,2):7},10)==set()
    assert m.mutual_strong({(1,2):21,(1,3):5,(4,2):7},10)=={(1,2)}
