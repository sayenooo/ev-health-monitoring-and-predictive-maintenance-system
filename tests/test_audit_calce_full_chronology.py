from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from audit_calce_full_chronology import timeline

def item(name,start,end):
    return dict(name=name,start=start,end=end)

def test_disjoint_unsorted():
    assert timeline([item("b","2020-01-03","2020-01-04"),item("a","2020-01-01","2020-01-02")]) == ([],[])

def test_nested_overlap_and_boundary():
    entries=[item("a","2020-01-01","2020-01-04"),item("b","2020-01-02","2020-01-03"),item("c","2020-01-04","2020-01-05")]
    assert timeline(entries)==([["a","b"]],[["a","c"]])

def test_equal_ranges_are_overlaps():
    assert timeline([item("a","2020-01-01","2020-01-02"),item("b","2020-01-01","2020-01-02")])==([["a","b"]],[])
