"""Descriptive condition confounding in an already exposed single-motor study."""
import hashlib
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PIN="901f145e821fde5521c6ffef72d76db37d28dd02"
FEATURES=("imbalance_sub1","imbalance_sub2","phase_sum_rms_sub1","phase_sum_rms_sub2","rms_sub1","rms_sub2","subsystem_rms_difference")
LOADS=(0,20,35)
SPEEDS=(500,1000,1500,2000,2500,3500)

def require(ok,msg):
    if not ok:raise ValueError(msg)

def concordance(pos,neg):
    require(bool(pos) and bool(neg),"empty classes")
    return sum((x>y)+0.5*(x==y) for x in pos for y in neg)/(len(pos)*len(neg))

def analyze(d):
    require(d["status"]=="PASS_DESCRIPTIVE" and d["physical_motor_count_publisher"]==1 and d["matched_bins"]==18 and d["scientific_acceptance"] is False,"scope")
    require(len(d["records"])==6 and len({r["sha256"] for r in d["records"]})==6,"record inventory")
    cells={}
    for r in d["records"]:
        for b in r["features"]["bins"]:
            if b["samples"]<10000:continue
            key=(r["load_nm"],r["shorted_turns"],b["speed_low_rpm"])
            require(key not in cells and all(math.isfinite(b[f]) for f in FEATURES),"duplicate or nonfinite")
            cells[key]=b
    require(set(cells)=={(l,s,v) for l in LOADS for s in (0,1) for v in SPEEDS},"condition inventory")
    results={}
    for f in FEATURES:
        deltas=[cells[l,1,v][f]-cells[l,0,v][f] for l in LOADS for v in SPEEDS]
        scores=lambda state,loads:[cells[l,state,v][f] for l in loads for v in SPEEDS]
        results[f]=dict(matched_positive=sum(x>0 for x in deltas),matched_negative=sum(x<0 for x in deltas),matched_ties=sum(x==0 for x in deltas),pooled_concordance=concordance(scores(1,LOADS),scores(0,LOADS)),within_load_concordance={str(l):concordance(scores(1,(l,)),scores(0,(l,))) for l in LOADS})
    return dict(status="PASS_DESCRIPTIVE_ONLY",physical_motors=1,matched_bins=18,condition_rows=36,features=results,model_fit=False,threshold_selected=False,independent_validation=False,scientific_acceptance=False)

def run(root=ROOT):
    b=(root/"reports/p05_pmsm_speed_stratified_20261212.json").read_bytes()
    require(any(hashlib.sha1(b"blob "+str(len(x)).encode()+b"\0"+x).hexdigest()==PIN for x in (b,b.replace(b"\r\n",b"\n"))),"input pin")
    return analyze(json.loads(b))

if __name__=="__main__":print(json.dumps(run(),indent=2,allow_nan=False))
