import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from audit_p06_cora_aggregation_sensitivity import ROOT,PINS,load,reconcile,run

def test_retained_receipts():
    r=run()
    assert r["all_devices"]["origins"]==7566
    assert r["unmodified_test_devices"]["origins"]==5080
    assert r["all_devices"]["metrics"]["ridge_delta"]["pooled_mae_v_relative_improvement"]==pytest.approx(-.2440969909455577)
    assert r["all_devices"]["metrics"]["ridge_delta"]["pooled_rmse_v_relative_improvement"]==pytest.approx(.03503789960088333)
    assert r["unmodified_test_devices"]["metrics"]["ridge_delta"]["pooled_mae_v_relative_improvement"]==pytest.approx(-.2022520327842099)
    assert not r["modified_device_removed_from_training"] and not r["scientific_acceptance"]

@pytest.mark.parametrize("case",["pin","metric","role","count","scope"])
def test_reject_inconsistent_receipt(case):
    c,h=[load(ROOT,p) for p in PINS]
    if case=="pin":h["source_pins"]["DUT1"]["sha256"]="0"*64
    elif case=="metric":h["folds"][0]["metrics"]["persistence"]["mae_v"]*=2
    elif case=="role":h["folds"][0]["train_devices"].append("DUT1")
    elif case=="count":h["folds"][0]["test_origins"]+=1
    else:h["scientific_acceptance"]=True
    with pytest.raises(ValueError):reconcile(c,h)
