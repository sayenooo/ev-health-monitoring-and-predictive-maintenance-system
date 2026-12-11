import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from audit_p05_pmsm_condition_confounding import run,concordance

def test_ties():
    assert concordance([1,2],[1,2])==.5
    with pytest.raises(ValueError):concordance([], [1])

def test_actual_retained_receipt():
    r=run();f=r["features"]
    assert f["rms_sub1"]["matched_positive"]==18
    assert f["rms_sub1"]["pooled_concordance"]==pytest.approx(2/3)
    assert all(x==1 for x in f["rms_sub1"]["within_load_concordance"].values())
    assert f["imbalance_sub2"]["pooled_concordance"]==pytest.approx(303/324)
    assert f["phase_sum_rms_sub1"]["matched_negative"]==18
    assert not r["scientific_acceptance"] and r["physical_motors"]==1
