"""Reconcile existing Autosun threshold-transfer receipts; no new fit or threshold."""
import hashlib
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PINS={
    "reports/p08_autosun_threshold_transfer_20261212.json": "a989e398e8fbb4a789e4285cb5f74813a4508c8c",
    "reports/p08_autosun_measured_prefix_label_20261211.json": "0aa0df1ee0cd5e1ab9849d2b0758f87366cfd93e"
}
EXPECTED={"5":(20455,1164),"10":(19470,859),"15":(18481,699)}
MODELS=("first_snapshot","measured_prefix")
COUNTS=("tp","fp","fn","tn")

def require(ok,msg):
    if not ok:raise ValueError(msg)

def load(root,path):
    b=(root/path).read_bytes()
    require(any(hashlib.sha1(b"blob "+str(len(x)).encode()+b"\0"+x).hexdigest()==PINS[path] for x in (b,b.replace(b"\r\n",b"\n"))),"receipt pin")
    return json.loads(b)

def counts(q,n,p):
    require(all(type(q[k]) is int and q[k]>=0 for k in COUNTS),"invalid confusion")
    require(q["tp"]+q["fn"]==p and q["fp"]+q["tn"]==n-p,"confusion denominator")

def reconcile(t,p):
    require(t["source_sha256"]==p["source_sha256"] and t["readme_sha256"]==p["readme_sha256"],"source pin")
    require(all(x["model_promoted"] is False and x["independent_network_validated"] is False and x["charging_b_original_target_validated"] is False for x in (t,p)),"scope")
    require(t["test_previously_exposed"] is True and t["verified_event_time"] is False and t["verified_receipt_clock"] is False,"temporal scope")
    result={}
    for k,(n,pos) in EXPECTED.items():
        q=t["landmarks"][k]; prior=p["landmarks"][k]
        require((q["n"],q["positive"])==(prior["n"],prior["positive"])==(n,pos),"cohort inventory")
        folds={f["test_fold"]:f for f in q["folds"]}; old={f["fold"]:f for f in prior["folds"]}
        require(len(q["folds"])==len(prior["folds"])==5 and set(folds)==set(old)==set(range(5)),"fold inventory")
        stats=[]
        for i,f in sorted(folds.items()):
            roles=f["roles"]; te=roles["test"]; ca=roles["calibration"]
            require(f["calibration_fold"]==(i+1)%5 and sum(v["n"] for v in roles.values())==n and sum(v["positive"] for v in roles.values())==pos,"role inventory")
            require((te["n"],te["positive"])==(old[i]["test_n"],old[i]["test_positive"]),"test denominator parity")
            for name in MODELS:
                m=f["models"][name]
                counts(m["calibration"],ca["n"],ca["positive"])
                require(m["calibration"]["fp"]<=m["calibration_negative_budget"]==math.floor(.1*(ca["n"]-ca["positive"])),"calibration cap")
                for mode in ("test_at_fixed_half","test_at_calibrated_threshold"):
                    counts(m[mode],te["n"],te["positive"])
            m=f["models"]["measured_prefix"]; b=f["models"]["first_snapshot"]["test_at_calibrated_threshold"]; c=m["test_at_calibrated_threshold"]; h=m["test_at_fixed_half"]
            stats.append(dict(fold=i,n=te["n"],positive=te["positive"],tp=c["tp"],fp=c["fp"],fn=c["fn"],tn=c["tn"],recall=c["tp"]/te["positive"],fpr=c["fp"]/(te["n"]-te["positive"]),half_tp=h["tp"],half_fp=h["fp"],baseline_tp=b["tp"],baseline_fp=b["fp"]))
        require(sum(x["n"] for x in stats)==n and sum(x["positive"] for x in stats)==pos,"coverage")
        for name in MODELS:
            for mode in ("test_at_fixed_half","test_at_calibrated_threshold"):
                require(all(sum(f["models"][name][mode][j] for f in folds.values())==q["summary"][name][mode][j] for j in COUNTS),"aggregate parity")
        sums=lambda key:sum(x[key] for x in stats)
        dt=sums("tp")-sums("half_tp");df=sums("fp")-sums("half_fp")
        result[k]=dict(n=n,positive=pos,folds=stats,net_tp_vs_half=dt,net_fp_vs_half=df,net_fp_per_net_tp=df/dt,net_tp_vs_first_snapshot=sums("tp")-sums("baseline_tp"),net_fp_vs_first_snapshot=sums("fp")-sums("baseline_fp"),both_goal_folds=sum(x["recall"]>=.7 and x["fpr"]<=.1 for x in stats),min_fold_recall=min(x["recall"] for x in stats),max_fold_fpr=max(x["fpr"] for x in stats),fold4_share_of_missed_positives=stats[4]["fn"]/sums("fn"),previous_experiment_brier_skill=prior["prefix_brier_skill_vs_first_snapshot"])
    return dict(status="PASS_SCOPED_RECEIPT_RECONCILIATION",landmarks=result,raw_replayed=False,new_model_fit=False,new_threshold_selected=False,verified_event_time=False,independent_network_validated=False,scientific_acceptance=False)

def run(root=ROOT):return reconcile(*(load(root,path) for path in PINS))
if __name__=="__main__":print(json.dumps(run(),indent=2,allow_nan=False))
