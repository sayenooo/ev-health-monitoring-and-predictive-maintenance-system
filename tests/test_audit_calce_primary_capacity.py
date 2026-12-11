from collections import Counter
from pathlib import Path
import sys
import pandas as pd
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import audit_calce_primary_capacity as m

def frame():
    return pd.DataFrame({"Cycle_Index":[1,1,1,1,2,2,3,3],"Step_Index":[6,7,7,7,7,7,7,7],
        "Current(A)":[1,-1,-1,-1,1,1,-2,-2],"Test_Time(s)":[0,0,1800,3600,0,3600,0,1800],
        "Voltage(V)":[4.2]*8})

def test_integral_and_original_cycle_gaps():
    qc=Counter()
    rows,offset=m.extract_cycles(frame(),10,qc)
    assert rows==[(11,1.),(13,1.)]
    assert offset==13 and qc["wrong_sign"]==1

def test_missing_columns_and_duplicate_timestamp():
    qc=Counter()
    rows,offset=m.extract_cycles(frame().drop(columns="Voltage(V)"),10,qc)
    assert not rows and offset==10 and qc["missing_columns"]==1
    f=frame()
    f.loc[2,"Test_Time(s)"]=0
    m.extract_cycles(f,0,qc)
    assert qc["cycles_with_duplicate_step_time"]==1

def test_parity_uses_cycle_keys_not_row_count():
    ref=pd.DataFrame({"cycle_number":[1,3],"discharge_capacity_Ah":[1.,1.]})
    assert m.compare([(1,1.),(3,1.)],ref)["capacity_parity"]
    got=m.compare([(1,1.),(2,1.)],ref)
    assert not got["capacity_parity"] and got["missing_historical_keys"]==1 and got["extra_reconstructed_keys"]==1

def test_duplicate_cycle_is_not_a_pass():
    ref=pd.DataFrame({"cycle_number":[1],"discharge_capacity_Ah":[1.]})
    assert not m.compare([(1,1.),(1,1.)],ref)["capacity_parity"]
