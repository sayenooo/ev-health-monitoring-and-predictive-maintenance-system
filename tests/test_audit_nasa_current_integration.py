from pathlib import Path
import sys
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from audit_nasa_current_integration import integrate

def test_constant_current_and_cutoff():
    r=integrate([0,1800,3600],[-2,-2,-2],[4,3,2.4])
    assert r["full_net_ah"]==pytest.approx(2)
    assert r["first_2p7v_net_ah"]==pytest.approx(1.5)

def test_sign_and_duplicate_timestamp():
    r=integrate([0,0,3600],[2,-2,-2],[4,4,3])
    assert r["full_net_ah"]==pytest.approx(2)
    assert r["duplicate_time_steps"]==1
    assert r["first_2p7v_net_ah"] is None

@pytest.mark.parametrize("t,i,v", [([1,0],[-1,-1],[4,3]),([0,1],[-1,float("nan")],[4,3]),([0,1],[-1,-1,-1],[4,3])])
def test_invalid_inputs(t,i,v):
    with pytest.raises(ValueError):
        integrate(t,i,v)
