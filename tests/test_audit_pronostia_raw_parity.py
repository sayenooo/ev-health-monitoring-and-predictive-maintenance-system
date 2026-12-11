from pathlib import Path
import sys
import numpy as np
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from audit_pronostia_raw_parity import parse,clock,time_flags

def test_csv_shape_and_clock():
    b=("9,30,10,500000,1.5,-2.5\n"*2560).encode()
    a=parse(b)
    assert a.shape==(2560,6)
    assert clock(a)==34210.5
    with pytest.raises(ValueError):parse(b"9,30,10,500000,1.5,-2.5")

def test_invalid_clock():
    with pytest.raises(ValueError):parse(("9,60,0,0,1,-1\n"*2560).encode())

def test_cadence_quarantine_does_not_repair_clock():
    t,valid=time_flags([100.,110.,100.,100.,140.],[1,2,3,4,5])
    assert valid.tolist()==[True,True,False,False,True]
    assert t.tolist()==[0.,10.,0.,0.,40.]
