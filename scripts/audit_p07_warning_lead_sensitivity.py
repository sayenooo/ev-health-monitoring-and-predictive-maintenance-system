"""Reconcile existing thermal receipts and describe lead-time sensitivity."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PINS={
    "reports/p07_mcmaster_warning_policy_20261212.json": "ab0a57c929aeff1437edc9f7508365d2a6160016",
    "reports/p07_mcmaster_crossing_episodes_20261212.json": "eb6349f0c02bc5d79dfbec37f0c0e08141771853",
    "reports/p07_mcmaster_thermal_forecast_20261212.json": "c07dce57743dd30a29461905038b7da590d7550f"
}
POLICIES=("trend","ridge","both","either")
COUNTS=("tp","fp","fn","tn")
LEADS=(30,60,90,120)

def require(ok,msg):
    if not ok:raise ValueError(msg)

def load(root,path):
    b=(root/path).read_bytes()
    require(any(hashlib.sha1(b"blob "+str(len(x)).encode()+b"\0"+x).hexdigest()==PINS[path] for x in (b,b.replace(b"\r\n",b"\n"))),"receipt pin")
    return json.loads(b)

def reconcile(w,e,f):
    require(w["archive_sha256"]==e["source_sha256"]==f["archive_sha256"],"source pin")
    require(all(x["oem_threshold_verified"] is False and x["model_promoted"] is False for x in (w,e,f)) and w["policy_selected"] is False,"scope")
    er={r["run"]:r for fold in e["folds"] for r in fold["runs"]}
    fr={r["run"]:r for fold in f["folds"] for r in fold["runs"]}
    wr={r["run"]:r for r in w["runs"]}
    require(len(wr)==len(er)==len(fr)==len(w["runs"])==14 and set(wr)==set(er)==set(fr),"run inventory")
    totals={k:{j:0 for j in COUNTS} for k in POLICIES}
    leads={k:[] for k in POLICIES}
    family={}
    observed=0
    for name,r in wr.items():
        ep,fc=er[name],fr[name]
        require(ep["origins"]==fc["origins"]==r["origins"] and ep["reference_c"]==r["reference_c"],"run parity")
        p=r["policies"]
        require(set(p)==set(POLICIES),"policy inventory")
        n=p["trend"]["at_risk"];pos=p["trend"]["positive"]
        obs=p["trend"]["observed_first_crossing_count"];observed+=obs
        require(obs in (0,1),"first crossing scope")
        g=family.setdefault(r["family"],dict(at_risk=0,positive=0,trend_fp=0,ridge_fp=0))
        g["at_risk"]+=n;g["positive"]+=pos;g["trend_fp"]+=p["trend"]["fp"];g["ridge_fp"]+=p["ridge"]["fp"]
        for k in POLICIES:
            q=p[k]
            require(q["at_risk"]==n and q["positive"]==pos and q["tp"]+q["fn"]==pos and q["fp"]+q["tn"]==n-pos and all(type(q[j]) is int and q[j]>=0 for j in COUNTS),"confusion counts")
            require(q["observed_first_crossing_count"]==obs and q["detected_first_crossing_count"]==len(q["earliest_warning_lead_seconds"])<=obs,"crossing count")
            require(all(0<s<=120 for s in q["earliest_warning_lead_seconds"]),"lead range")
            for j in COUNTS:totals[k][j]+=q[j]
            leads[k].extend(q["earliest_warning_lead_seconds"])
        for k,old in (("trend","linear_trend"),("ridge","ridge_delta")):
            require(all(p[k][j]==fc["metrics"]["reference_crossing"][old][j] for j in COUNTS),"forecast count parity")
            z=ep["models"][old]
            require(z["observed_upcrossings"]==z["evaluable_upcrossings"]==obs and sorted(z["lead_seconds"])==sorted(p[k]["earliest_warning_lead_seconds"]),"episode parity")
        for j in ("tp","fp"):
            require(p["both"][j]+p["either"][j]==p["trend"][j]+p["ridge"][j] and p["both"][j]<=min(p["trend"][j],p["ridge"][j]) and p["either"][j]>=max(p["trend"][j],p["ridge"][j]),"union intersection parity")
    require(observed==3 and sum(v["at_risk"] for v in family.values())==3405 and sum(v["positive"] for v in family.values())==36,"overall inventory")
    for k in POLICIES:
        require(all(totals[k][j]==w["policies"][k][j] for j in COUNTS) and sorted(leads[k])==sorted(w["policies"][k]["earliest_warning_lead_seconds"]),"aggregate parity")
    return dict(status="PASS_SCOPED_RECEIPT_RECONCILIATION",observed_crossings=observed,family=family,confusion=totals,lead_at_least_seconds={k:{str(s):sum(x>=s for x in leads[k]) for s in LEADS} for k in POLICIES},raw_replayed=False,new_model_fit=False,policy_selected=False,oem_threshold_verified=False,scientific_acceptance=False)

def run(root=ROOT):return reconcile(*(load(root,p) for p in PINS))
if __name__=="__main__":print(json.dumps(run(),indent=2))
