import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from audit_p08_prefix_transfer_burden import ROOT,PINS,load,reconcile,run

def test_retained_receipts():
    r=run()["landmarks"]
    assert [r[k]["net_tp_vs_half"] for k in ("5","10","15")]==[332,196,140]
    assert [r[k]["net_fp_vs_half"] for k in ("5","10","15")]==[1928,1862,1788]
    assert [r[k]["net_tp_vs_first_snapshot"] for k in ("5","10","15")]==[94,61,50]
    assert [r[k]["net_fp_vs_first_snapshot"] for k in ("5","10","15")]==[-8,-32,-13]
    assert [r[k]["both_goal_folds"] for k in ("5","10","15")]==[1,2,2]

@pytest.mark.parametrize("case",["pin","scope","denominator","budget","aggregate"])
def test_reject_inconsistent_receipt(case):
    t,p=[load(ROOT,path) for path in PINS]
    f=t["landmarks"]["5"]["folds"][0]
    if case=="pin":t["source_sha256"]="bad"
    elif case=="scope":t["verified_event_time"]=True
    elif case=="denominator":f["roles"]["test"]["positive"]+=1
    elif case=="budget":f["models"]["measured_prefix"]["calibration_negative_budget"]+=1
    else:t["landmarks"]["5"]["summary"]["measured_prefix"]["test_at_fixed_half"]["tp"]+=1
    with pytest.raises(ValueError):reconcile(t,p)
