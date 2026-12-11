"""Integrity and input contract smoke test ONLY; no external or development outcomes."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import joblib
import numpy as np
from strict_calibration_v14 import ROOT

REPO=ROOT.parents[2]
RECEIPT=REPO/"reports/battery_a_frozen_candidate_20261211/freeze_receipt.json"
def require(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def check_input(profile,features,names):
    if profile not in ("brand1","brand2","brand3"):return "ABSTAIN_UNKNOWN_PROFILE"
    if type(features) is not dict or set(features)!=set(names):return "ABSTAIN_FEATURE_CONTRACT"
    if any(type(features[k]) not in (int,float) or not math.isfinite(features[k]) for k in names):return "ABSTAIN_INVALID_VALUE"
    return "FEATURE_CONTRACT_ONLY"

def run(bundle):
    receipt=json.loads(RECEIPT.read_text())
    manifest=json.loads((bundle/"manifest.json").read_text())
    p=ROOT/"data/processed/vehicle_feature_names.json"
    require(sha(p)==receipt["feature_names_sha256"],"feature order pin")
    names=json.loads(p.read_text())
    require(manifest["feature_names"]==names and len(names)==324,"feature names mismatch")
    for key in ("source_hashes","profiles","versions","seed","selection_protocol_sha256","script_sha256","status"):
        require(manifest[key]==receipt[key],"manifest receipt mismatch: "+key)
    require(manifest["external_evaluation_performed"] is False and manifest["promotion_allowed"] is False,"research only")
    # No data are evaluated: the only model query is one synthetic zero-vector
    # to exercise serialization and interface. Never publish its score.
    synthetic={n:0.0 for n in names}
    cases={"valid_schema":check_input("brand1",synthetic,names),
      "unknown_profile":check_input("new_fleet",synthetic,names),
      "missing_feature":check_input("brand1",{k:v for k,v in synthetic.items() if k!=names[0]},names),
      "extra_label":check_input("brand1",{**synthetic,"label":1},names),
      "nan":check_input("brand1",{**synthetic,names[0]:float("nan")},names),
      "bool_value":check_input("brand1",{**synthetic,names[0]:True},names)}
    require(list(cases.values())==["FEATURE_CONTRACT_ONLY","ABSTAIN_UNKNOWN_PROFILE","ABSTAIN_FEATURE_CONTRACT","ABSTAIN_FEATURE_CONTRACT","ABSTAIN_INVALID_VALUE","ABSTAIN_INVALID_VALUE"],"guard regression")
    verified=[]
    for record in receipt["profiles"]:
        brand=record["profile"]
        require(brand in ("brand1","brand2","brand3") and record["artifact"]==brand+".joblib","artifact name")
        path=bundle/record["artifact"]
        require(path.is_file() and not path.is_symlink() and sha(path)==record["artifact_sha256"],"artifact hash mismatch")
        meta=json.loads((bundle/(brand+".json")).read_text())
        require({k:v for k,v in meta.items() if k!="calibration_scores"}==record,"profile metadata mismatch")
        cs=np.asarray(meta["calibration_scores"],float)
        require(cs.ndim==1 and len(cs)==record["calibration_evs"] and np.isfinite(cs).all() and np.all(np.diff(cs)>=0),"calibration values")
        rank=math.ceil((len(cs)+1)*.9)
        require(rank<=len(cs) and cs[rank-1]==record["threshold"],"threshold drift")
        # Only the exact previously generated trusted artifact is deserialized.
        model=joblib.load(path)
        require(model.n_features_in_==324 and list(model.classes_)==[0,1],"model interface")
        score=model.predict_proba(np.zeros((1,324),dtype=float))
        require(score.shape==(1,2) and np.isfinite(score).all(),"synthetic interface")
        verified.append(brand)
    require(len(set(verified))==3,"profile count")
    return dict(status="FROZEN_BUNDLE_INTERFACE_VERIFIED",profiles=verified,guard_cases=cases,
      synthetic_only=True,external_cohort_accessed=False,external_evaluation_performed=False,
      raw_feature_semantics_verified=False,independent_final_test=False,promotion_allowed=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--bundle",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();z=run(a.bundle)
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
