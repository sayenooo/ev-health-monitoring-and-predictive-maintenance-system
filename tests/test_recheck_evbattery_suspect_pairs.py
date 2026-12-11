from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import recheck_evbattery_suspect_pairs as m

def test_reference_mapping_is_bijective():
    assert len(m.REFERENCE)==49
    assert len({x for x,y in m.REFERENCE})==len({y for x,y in m.REFERENCE})==49

def test_reference_account_counts_wrong_pairs():
    x=m.reference_account({(1,2),(3,4)}, {(1,2),(3,5)})
    assert x==dict(found_pairs=2,reference_pairs=2,correctly_recovered_pairs=1,nonreference_pairs=1,missed_reference_pairs=1)

def test_sessions_not_windows_count_as_evidence():
    rng=np.random.default_rng(8)
    a=np.column_stack((rng.normal(-20,3,128),np.linspace(40,60,128),np.linspace(3.8,3.95,128),np.linspace(3.78,3.93,128),np.full(128,25.),np.full(128,23.)))
    got=m.pair_evidence([("1",a)]*5,[("1",a)])
    assert got["matched_left_windows"]==5
    assert got["matched_distinct_sessions"]==1
    assert not got["at_least_three_sessions"]
    got=m.pair_evidence([(str(i),a) for i in range(3)],[(str(i),a) for i in range(3)])
    assert got["at_least_three_sessions"]
    assert not m.pair_evidence([("a",a)],[("b",a)])["matched_left_windows"]
