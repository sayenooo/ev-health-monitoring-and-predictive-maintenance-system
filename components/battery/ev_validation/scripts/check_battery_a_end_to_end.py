"""Synthetic integration smoke only. No independent source or outcomes.
Never publish synthetic scores as real predictions.
"""
import argparse
import json
from pathlib import Path
import joblib
import numpy as np
from battery_a_raw_feature_adapter import CHANNELS, FeatureCensus, names, require
from check_frozen_battery_a_bundle import run as verify_bundle, RECEIPT, sha

def synthetic():
    a=np.zeros((128,8),dtype=np.float64)
    t=np.arange(128,dtype=float)
    a[:,0]=0.1+0.001*t
    a[:,1]=-15-0.02*t
    a[:,2]=40+0.1*t
    a[:,3]=3.6+0.0001*t
    a[:,4]=a[:,3]-0.01
    a[:,5]=25+0.002*t
    a[:,6]=a[:,5]-1
    a[:,7]=t*10
    return a

def infer(bundle,record,entry,source_verified=False):
    # Source admission is intentionally impossible in this smoke workflow.
    if source_verified:raise ValueError("external scoring not authorized by smoke tool")
    if entry["features"] is None:return "ABSTAIN_INVALID_OR_EMPTY"
    if record is None:return "ABSTAIN_UNKNOWN_PROFILE"
    # Explicit synthetic scope only, including infeasible research candidate.
    path=bundle/record["artifact"]
    require(sha(path)==record["artifact_sha256"],"artifact pin")
    features=entry["features"]
    require(tuple(features)==names(),"feature order")
    x=np.array([list(features.values())],dtype=float)
    require(x.shape==(1,324) and np.isfinite(x).all(),"feature matrix")
    model=joblib.load(path)
    raw=float(model.predict_proba(x)[0,1])
    require(np.isfinite(raw) and 0<=raw<=1,"invalid synthetic score")
    meta=json.loads((bundle/(record["profile"]+".json")).read_text())
    cal=np.asarray(meta["calibration_scores"],dtype=float)
    rank_score=1-(1+np.sum(cal>=raw))/(len(cal)+1)
    require(0<=rank_score<=1,"calibration rank")
    decision=raw>record["threshold"]
    require(type(decision) is bool,"decision contract")
    return "SYNTHETIC_INTERFACE_OK"

def run(bundle):
    verification=verify_bundle(bundle)
    require(verification["status"]=="FROZEN_BUNDLE_INTERFACE_VERIFIED","bundle verification")
    receipt=json.loads(RECEIPT.read_text())
    records={r["profile"]:r for r in receipt["profiles"]}
    c=FeatureCensus(CHANNELS);a=synthetic()
    c.add("synthetic_ev","synthetic_member_1",a)
    c.add("synthetic_ev","synthetic_member_2",a+np.array([.1,0,0,0,0,0,0,1280]))
    c.add("invalid_ev","invalid_member",a[:127])
    out=c.finish()
    good=out["synthetic_ev"]
    require(good["selected"]==2 and good["features"] is not None,"synthetic fixture")
    cases={p:infer(bundle,r,good) for p,r in records.items()}
    cases["unknown_profile"]=infer(bundle,None,good)
    cases["invalid_input"]=infer(bundle,records["brand1"],out["invalid_ev"])
    try:infer(bundle,records["brand1"],good,source_verified=True)
    except ValueError:cases["external_scoring"]="BLOCKED"
    require(all(cases[p]=="SYNTHETIC_INTERFACE_OK" for p in records),"profile integration")
    require(cases["unknown_profile"]=="ABSTAIN_UNKNOWN_PROFILE" and cases["invalid_input"]=="ABSTAIN_INVALID_OR_EMPTY" and cases["external_scoring"]=="BLOCKED","fail closed integration")
    return dict(status="SYNTHETIC_END_TO_END_PASS",cases=cases,features=324,synthetic_snippets=2,
        external_source_accessed=False,external_model_evaluated=False,raw_external_semantics_verified=False,
        independent_final_test=False,promotion_allowed=False)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--bundle",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();z=run(a.bundle)
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
