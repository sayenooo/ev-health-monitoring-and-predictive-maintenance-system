import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from audit_p09_jiaxing_transfer_receipts import ROOT,PINS,load,reconcile,run
def test_retained_receipts():
    r=run()
    for k in ("5","10","15"):
        for name in ("lgbm_original_history","lgbm_expanded_history"):
            assert r["landmarks"][k][name]["relative_brier_skill_vs_history_logistic"]<0
    assert not r["independent_network_validated"] and not r["per_session_identity_reconciled"]
@pytest.mark.parametrize("case",["pin","lag","scope","count","metric"])
def test_reject_bad_receipts(case):
    h,b=[load(ROOT,p) for p in PINS]
    if case=="pin":b["source_sha256"]="bad"
    elif case=="lag":b["assumed_reporting_lag_hours"]=0
    elif case=="scope":b["independent_network_verified"]=True
    elif case=="count":b["results"]["5"]["lgbm_original_history"]["test"]["tp"]+=1
    else:b["results"]["5"]["lgbm_original_history"]["test"]["recall"]=0
    with pytest.raises(ValueError):reconcile(h,b)
