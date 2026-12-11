"""Reconcile retained same-release Jiaxing transfer evidence; not an external test."""
import hashlib
import json
import math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PINS={
    "reports/autosun_charging_source_audit_20261211/jiaxing_post_history_receipt.json": "89c7397530bb00b53726b12907bf15b7ec84cf21",
    "reports/autosun_charging_source_audit_20261211/jiaxing_lightgbm_receipt.json": "f10bf4baf5130307fc5625acb35b3898a02fde24"
}
LANDMARKS={"5":(104970,3634),"10":(98787,2646),"15":(91811,1983)}
COUNTS=("tp","fp","tn","fn")
def require(ok,msg):
    if not ok:raise ValueError(msg)
def load(root,path):
    b=(root/path).read_bytes()
    require(any(hashlib.sha1(b"blob "+str(len(x)).encode()+b"\0"+x).hexdigest()==PINS[path] for x in (b,b.replace(b"\r\n",b"\n"))),"receipt pin")
    return json.loads(b)
def check(q):
    require(all(type(q[k]) is int and q[k]>=0 for k in COUNTS),"invalid confusion")
    require(q["tp"]+q["fn"]==q["positives"] and q["fp"]+q["tn"]==q["n"]-q["positives"],"confusion denominator")
    for k in ("brier","roc_auc","recall","fpr"):
        require(math.isfinite(q[k]) and 0<=q[k]<=1,"invalid metric")
    require(math.isclose(q["recall"],q["tp"]/q["positives"],rel_tol=1e-12) and math.isclose(q["fpr"],q["fp"]/(q["n"]-q["positives"]),rel_tol=1e-12),"metric parity")
def reconcile(h,b):
    require(h["source_sha256"]==b["source_sha256"] and h["qc"]==b["qc"] and h["history_qc"]==b["history_qc"] and h["split_sizes"]==b["split_sizes"],"source/split parity")
    require(h["assumed_reporting_lag_hours"]==b["assumed_reporting_lag_hours"]==24,"lag")
    for d in (h,b):
        require(d["previous_holdout_exposed"] is True,"exposure flag")
        for flag in ("physical_post_identity_verified","receipt_clock_verified","prospective_activity_verified","healthcar_target_mapping_verified","independent_network_verified","model_promoted","scientific_acceptance"):require(d[flag] is False,"scope")
    result={}
    for k,(n,p) in LANDMARKS.items():
        ref=h["results"][k]["calendar_history"]
        methods={"logistic_history":ref,**b["results"][k]}
        output={}
        for name,m in methods.items():
            for role in ("calibration","test"):
                q=m[role];check(q)
                require((q["n"],q["positives"])==(ref[role]["n"],ref[role]["positives"]),"role counts")
            require(m["calibration"]["fpr"]<=.1 and (m["test"]["n"],m["test"]["positives"])==(n,p),"cap or test counts")
            q=m["test"];r=ref["test"]
            output[name]=dict(brier=q["brier"],recall=q["recall"],fpr=q["fpr"],roc_auc=q["roc_auc"],relative_brier_skill_vs_history_logistic=1-q["brier"]/r["brier"],net_tp_vs_history_logistic=q["tp"]-r["tp"],net_fp_vs_history_logistic=q["fp"]-r["fp"])
        result[k]=output
    return dict(status="PASS_SCOPED_RECEIPT_COMPARISON",landmarks=result,matched_aggregate_denominators=True,per_session_identity_reconciled=False,receipt_clock_verified=False,raw_replayed=False,new_model_fit=False,independent_network_validated=False,scientific_acceptance=False)
def run(root=ROOT):return reconcile(*(load(root,p) for p in PINS))
if __name__=="__main__":print(json.dumps(run(),indent=2,allow_nan=False))
