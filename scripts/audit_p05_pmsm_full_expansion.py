"""Expand pinned PMSM recording inventory, freeze thresholds on exposed records only."""
import argparse
import json
from pathlib import Path
import numpy as np
from sklearn.metrics import roc_auc_score
from audit_p05_pmsm_paired_schema import inspect
from audit_p05_pmsm_speed_stratified import summarize, MIN_COUNT
from probe_p05_pmsm_metadata import fetch
from probe_p05_pmsm_alternative import ZENODO

LOADS=(0,5,10,15,20,25,30,35)
STATES=("0z","1zu","2zv","3zu","4zv","5zu","6zu")
EXPOSED={(l,s) for l in (0,20,35) for s in STATES[:2]}
METHODS=("raw_imbalance","absolute_range")

def read(p):
    return json.loads(Path(p).read_text())

def write(p,d):
    Path(p).write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")

def acquire(load,manifest,output):
    assert load in LOADS
    meta,_=fetch(ZENODO)
    assert str(meta["id"])=="13889418" and meta["metadata"]["license"]["id"]=="cc-by-4.0"
    entries={x["key"]:x for x in meta["files"]}
    pins={x["name"]:x for x in manifest["files"]}
    assert len(entries)==len(pins)==56 and set(entries)==set(pins)
    for name,p in pins.items():
        assert (entries[name]["size"],entries[name]["checksum"])==(p["bytes"],p["checksum"])
    rows=[]; errors=[]
    for state in STATES:
        name=f"spd10-5000rpm_flt{state}_{load}NM.mat"
        try:
            r=inspect(entries[name],pins[name]["checksum"].removeprefix("md5:"),load,int(state[0]),feature_fn=summarize)
            assert len(r["schema"])==21 and all(x["shape"]==[415001,1] for x in r["schema"])
            assert len(r["qc"])==21 and all(x["finite"]==x["values"]==415001 for x in r["qc"])
            rows.append({k:v for k,v in r.items() if k not in ("schema","qc")}|{"state_code":state,"previously_exposed":(load,state) in EXPOSED})
        except Exception as exc:
            errors.append({"name":name,"error_type":type(exc).__name__,"http":getattr(exc,"code",None)})
    write(output,{"load_nm":load,"records":rows,"errors":errors})
    print(json.dumps({"load_nm":load,"verified_records":len(rows),"errors":errors}))
    if errors: raise SystemExit(1)

def scores(b):
    x=b["imbalance_sub2"]
    return {"raw_imbalance":x,"absolute_range":x*b["rms_sub2"]}

def evaluate(folder,prior,manifest,output):
    parts=[read(p) for p in sorted(Path(folder).rglob("load-*.json"))]
    assert len(parts)==8 and {x["load_nm"] for x in parts}==set(LOADS) and not any(x["errors"] for x in parts)
    records=[x for part in parts for x in part["records"]]
    assert len(records)==56 and {(x["load_nm"],x["state_code"]) for x in records}=={(l,s) for l in LOADS for s in STATES}
    assert len({x["sha256"] for x in records})==56
    pins={x["name"]:x for x in manifest["files"]}
    for x in records:
        assert x["file"] in pins and x["bytes"]==pins[x["file"]]["bytes"] and "md5:"+x["md5"]==pins[x["file"]]["checksum"]
        assert x["previously_exposed"]==((x["load_nm"],x["state_code"]) in EXPOSED)
    originals={(x["load_nm"],x["shorted_turns"]):x for x in prior["records"]}
    assert len(originals)==6
    for x in records:
        if x["previously_exposed"]:
            old=originals[(x["load_nm"],x["shorted_turns"])]
            assert x["sha256"]==old["sha256"]
            for a,b in zip(x["features"]["bins"],old["features"]["bins"],strict=True):
                assert a["samples"]==b["samples"] and a["speed_low_rpm"]==b["speed_low_rpm"]
                if a["samples"]>=MIN_COUNT:
                    assert all(np.isclose(scores(a)[m],scores(b)[m],rtol=1e-10,atol=1e-12) for m in METHODS)
    thresholds={}
    for m in METHODS:
        # Use the original retained aggregate only, not the new recordings.
        neg=sorted([scores(b)[m] for r in prior["records"] if r["shorted_turns"]==0 for b in r["features"]["bins"] if b["samples"]>=MIN_COUNT],reverse=True)
        assert len(neg)==18
        thresholds[m]=float(np.nextafter(neg[int(.1*len(neg))],np.inf))
    predictions=[]
    for r in records:
        if r["previously_exposed"]: continue
        for b in r["features"]["bins"]:
            if b["samples"]<MIN_COUNT: continue
            s=scores(b)
            for m in METHODS:
                predictions.append({"method":m,"load_nm":r["load_nm"],"state_code":r["state_code"],"speed_low_rpm":b["speed_low_rpm"],"score":s[m],"alert":bool(s[m]>=thresholds[m])})
    def metrics(rows):
        neg=[x for x in rows if x["state_code"]=="0z"]; pos=[x for x in rows if x["state_code"]!="0z"]
        fp=sum(x["alert"] for x in neg); tp=sum(x["alert"] for x in pos)
        return {"positive_bins":len(pos),"negative_bins":len(neg),"tp":tp,"fp":fp,"recall":tp/len(pos) if pos else None,"fpr":fp/len(neg) if neg else None,"auc":float(roc_auc_score([x["state_code"]!="0z" for x in rows],[x["score"] for x in rows])) if pos and neg else None}
    summary={}
    for m in METHODS:
        rows=[x for x in predictions if x["method"]==m]
        fresh_load=[x for x in rows if x["load_nm"] not in (0,20,35)]
        summary[m]={"new_loads":metrics(fresh_load),"new_faults_at_exposed_loads":metrics([x for x in rows if x["load_nm"] in (0,20,35)]),"per_load":{str(l):metrics([x for x in rows if x["load_nm"]==l]) for l in LOADS},"per_fault_state":{s:metrics([x for x in rows if x["state_code"]==s]) for s in STATES[1:]}}
    result={"status":"PASS_EXPLORATORY","records":56,"previously_exposed":6,"new_records":50,"thresholds":thresholds,"summary":summary,"predictions":predictions,"record_receipts":records,"physical_motors":1,"scientific_acceptance":False,"model_promoted":False,"raw_data_retained":False}
    write(output,result)
    print(json.dumps({k:result[k] for k in ("status","records","new_records","thresholds","summary")},indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("acquire");a.add_argument("load",type=int);a.add_argument("manifest");a.add_argument("output")
    e=sub.add_parser("evaluate");e.add_argument("folder");e.add_argument("prior");e.add_argument("manifest");e.add_argument("output")
    a=p.parse_args()
    if a.cmd=="acquire":acquire(a.load,read(a.manifest),a.output)
    else:evaluate(a.folder,read(a.prior),read(a.manifest),a.output)
