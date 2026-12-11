import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from reconcile_p04_fit_receipts import PINS,ROOT,read,reconcile,run

def test_actual_retained_receipts():
    r=run()
    assert r["total_fit_calls"]==50 and r["estimator_fit_calls"]==48
    assert r["explicit_declared_group_checks"]==27
    assert r["charging_b_calibration_boundary_excluded"]==16
    assert not r["scientific_acceptance"] and not r["physical_identity_verified"]

@pytest.mark.parametrize("case",["overlap","scope","count","clock","calibration","digest"])
def test_reject_inconsistent_evidence(case):
    j={k:read(ROOT,k) for k in PINS}
    if case=="overlap":
        f=j["nasa"]["receipts"][0]
        f["roles"]["test"]["groups"]=f["roles"]["fit"]["groups"]
    elif case=="scope":j["motor"]["scientific_acceptance"]=True
    elif case=="count":j["inverter"]["actual_fits"]=7
    elif case=="clock":j["charging_b"]["roles"]["train"]["label_available_max"]="2022-01-01 00:00:00"
    elif case=="calibration":j["charging_b"]["later_calibration_rows"]+=1
    else:j["thermal"]["folds"][0]["model_artifact_sha256"]="bad"
    with pytest.raises(ValueError):reconcile(j)
