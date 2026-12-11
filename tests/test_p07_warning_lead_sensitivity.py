import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from audit_p07_warning_lead_sensitivity import ROOT,PINS,load,reconcile,run

def test_retained_receipts():
    r=run()
    assert r["observed_crossings"]==3
    assert r["lead_at_least_seconds"]["trend"]=={"30":3,"60":3,"90":3,"120":0}
    assert r["lead_at_least_seconds"]["ridge"]=={"30":3,"60":1,"90":0,"120":0}
    assert r["family"]["HWFET"]["trend_fp"]==19
    assert r["family"]["HWFET"]["ridge_fp"]==2
    assert not r["scientific_acceptance"]

@pytest.mark.parametrize("case",["pin","scope","count","lead","union"])
def test_reject_inconsistent_receipt(case):
    w,e,f=[load(ROOT,p) for p in PINS]
    if case=="pin":w["archive_sha256"]="bad"
    elif case=="scope":w["oem_threshold_verified"]=True
    elif case=="count":w["runs"][0]["origins"]+=1
    elif case=="lead":w["runs"][0]["policies"]["ridge"]["earliest_warning_lead_seconds"]=[121]
    else:w["runs"][0]["policies"]["both"]["tp"]+=1
    with pytest.raises(ValueError):reconcile(w,e,f)
