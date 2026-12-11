"""Reconcile retained CORA receipts and quantify aggregation sensitivity only."""
import hashlib
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PINS={
"p06_cora_igbt_causal_indicator_20261211.json":"d9b8320dde29c5cbb383772c717677a0e08d61cb",
"p06_cora_igbt_heldout_dut_20261211.json":"5a60afaafa8b8b80a5d72f3a77a093938e52c5ad",
}
METHODS=("persistence","quarter_trend","ridge_delta","two_bin_trend")
COUNTS={"DUT1":2995,"DUT2":2486,"DUT3":2085}

def require(ok,msg):
    if not ok:raise ValueError(msg)

def load(root,name):
    b=(root/"reports"/name).read_bytes()
    require(any(hashlib.sha1(b"blob "+str(len(x)).encode()+b"\0"+x).hexdigest()==PINS[name] for x in (b,b.replace(b"\r\n",b"\n"))),"receipt pin")
    return json.loads(b)

def aggregate(folds):
    n=sum(f["test_origins"] for f in folds)
    m={}
    for k in METHODS:
        m[k]=dict(
            equal_device_mae_v=math.fsum(f["metrics"][k]["mae_v"] for f in folds)/len(folds),
            pooled_mae_v=math.fsum(f["test_origins"]*f["metrics"][k]["mae_v"] for f in folds)/n,
            pooled_rmse_v=math.sqrt(math.fsum(f["test_origins"]*f["metrics"][k]["rmse_v"]**2 for f in folds)/n))
    for k,v in m.items():
        for metric in ("equal_device_mae_v","pooled_mae_v","pooled_rmse_v"):
            v[metric+"_relative_improvement"]=1-v[metric]/m["persistence"][metric]
    return dict(devices=[f["test_device"] for f in folds],origins=n,metrics=m)

def reconcile(c,h):
    require(c["scientific_acceptance"] is False and h["scientific_acceptance"] is False and h["whole_ev_inverter_validation"] is False and h["model_promoted"] is False and h["gate_qualified_equivalence"] is False,"scope")
    ds={d["device"]:d for d in c["devices"]}
    fs={f["test_device"]:f for f in h["folds"]}
    require(len(c["devices"])==len(h["folds"])==3 and set(ds)==set(fs)==set(COUNTS),"device inventory")
    for k,n in COUNTS.items():
        d,f=ds[k],fs[k]
        require(d["source"]==h["source_pins"][k],"source pin mismatch")
        require(d["evaluation"]["eligible_origins"]==d["evaluation"]["potential_origins"]==f["test_origins"]==n,"origin count")
        require(f["modified_test_device"]==d["modified_device"]==(k=="DUT2"),"modified device flag")
        require(set(f["train_devices"])==set(COUNTS)-{k} and f["train_counts"]=={j:COUNTS[j] for j in COUNTS if j!=k},"declared role mismatch")
        require(f["prefix_feature_check"]["feature_invariance"] is True and d["prefix_invariance"] is True,"causal flag")
        for old,new in (("persistence","persistence"),("past_two_bin_trend","two_bin_trend")):
            for metric in ("mae","rmse"):
                require(d["evaluation"]["metrics"][old][metric]==f["metrics"][new][metric+"_v"],"baseline metric mismatch")
        require(set(f["metrics"])==set(METHODS),"method inventory")
        for m in f["metrics"].values():
            require(math.isfinite(m["mae_v"]) and math.isfinite(m["rmse_v"]) and 0<m["mae_v"]<=m["rmse_v"],"invalid metrics")
    require(h["total_test_origins"]==c["aggregate"]["eligible_origins"]==sum(COUNTS.values()),"total count")
    all_folds=aggregate(list(fs.values()))
    for k in METHODS:
        require(math.isclose(all_folds["metrics"][k]["equal_device_mae_v"],h["equal_device_mean_mae_v"][k],rel_tol=1e-12),"equal-device MAE mismatch")
    return dict(status="PASS_SCOPED_AGGREGATE_SENSITIVITY",all_devices=all_folds,unmodified_test_devices=aggregate([fs[k] for k in ("DUT1","DUT3")]),modified_device_removed_from_training=False,raw_replayed=False,new_model_fit=False,whole_ev_inverter_validation=False,scientific_acceptance=False)

def run(root=ROOT):
    return reconcile(*(load(root,p) for p in PINS))

if __name__=="__main__":print(json.dumps(run(),indent=2,allow_nan=False))
