"""Audit retained pilot receipts, not raw data, model binaries or physical identity."""
import hashlib
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PINS={
    "nasa": "fe360e64bff51cf87d01fc32763fe5ed070dc7b1",
    "motor": "1ce0aab4f22c397ed770c38c02a8084362c1d901",
    "inverter": "42a05523af9451aa46a2aad86df288d2675cc219",
    "thermal": "bd2ea1aaa9b04e4020e329b2a5ecf979bad0cfff",
    "charging_a": "e4b69d7722e3a1fbd8df3ace3408a949167d989f",
    "charging_b": "fe03ea17e249b1b85092d758a107a65b0120e1fa"
}

def require(ok,msg):
    if not ok: raise ValueError(msg)

def read(root,name):
    raw=(root/"reports"/f"{name}_prospective_fit_receipts_20261211.json").read_bytes()
    require(any(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==PINS[name] for b in (raw,raw.replace(b"\r\n",b"\n"))),"receipt pin: "+name)
    j=json.loads(raw)
    return j.get("result",j)

def digest(v):
    require(isinstance(v,str) and re.fullmatch("[0-9a-f]{64}",v) is not None,"invalid SHA256")

def role(p):
    require(type(p["rows"]) is int and p["rows"]>0,"role rows")
    for k in ("ordered_keys_sha256","features_sha256","target_sha256"):digest(p[k])

def full_fit(f):
    require(f["actual_fit_invoked"] is True and f["group_overlap"] is False,"fit status")
    for k in ("historical_fit_attested","physical_identity_verified","scientific_acceptance","deployment_authorized"):require(f[k] is False,"scope flag")
    digest(f["source_sha256"]);digest(f["model_artifact_sha256"])
    roles=f["roles"]
    require(set(roles) in ({"fit","calibration","test"},{"fit","tuning","calibration","test"}),"roles")
    seen=set()
    for p in roles.values():
        role(p);g=p["groups"]
        require(bool(g) and len(g)==len(set(g)) and not seen.intersection(g),"declared group overlap")
        seen.update(g)

def reconcile(j):
    n,m,i,t,a,b=(j[k] for k in PINS)
    for v in j.values():
        require(v["scientific_acceptance"] is False and v["historical_artifacts_replaced"] is False and v["artifacts_retained"] is False,"pilot scope")
    af=[f["rf_fit"]["fit_receipt"] for f in a["folds"] if f["rf_fit"]]
    full=n["receipts"]+[f[k] for f in m["receipts"] for k in ("initial_fit","final_refit")]+af
    require(len({f["run_id"] for f in full})==len(full)==27,"fit id inventory")
    for f in full:full_fit(f)
    iv=[f for x in i["results"] for f in x["fits"]]
    require(len(iv)==i["actual_fits"]==8,"inverter fit count")
    for f in iv:
        role(f);digest(f["artifact_sha256"])
    require(len(t["folds"])==t["actual_fits"]==12,"thermal count")
    for f in t["folds"]:
        require(f["artifact_verified_in_execution"] is True,"thermal artifact status")
        digest(f["model_artifact_sha256"])
        for p in f["roles"].values():role(p);require(p["group_count"]>0,"thermal group count")
    require(len(af)==a["actual_model_fits"]==1 and len(a["folds"])==a["baseline_runs"]==4,"charging A count")
    require(all(f["baseline_calibration"]["budget_met"] is True for f in a["folds"]),"baseline budget")
    ordered=[b["roles"][k] for k in ("train","selection","calibration","test")]
    for p in ordered:
        require(p["rows"]>0 and p["start_min"]<=p["start_max"]<=p["label_available_max"],"charging clock range")
        for k in ("row_ids_sha256","numeric_features_sha256","categorical_features_sha256","target_sha256"):digest(p[k])
    require(all(x["label_available_max"]<y["start_min"] for x,y in zip(ordered,ordered[1:])),"charging boundary")
    require(b["source_posts_seen_in_train"]==ordered[-1]["rows"]==155841,"charging post scope")
    require(b["actual_model_fits"]==1 and b["actual_calibrator_fits"]==2,"charging B fit count")
    require(b["final_calibration"]["rows"]==ordered[2]["rows"]==57535,"final calibration counts")
    # The pilot explicitly purges labels crossing its calibration midpoint.
    excluded=ordered[2]["rows"]-b["early_calibration"]["rows"]-b["later_calibration_rows"]
    require(b["early_calibration"]["rows"]==28751 and b["later_calibration_rows"]==28768 and excluded==16,"calibration counts with boundary purge")
    counts=dict(battery=len(n["receipts"]),motor=2*len(m["receipts"]),inverter=len(iv),thermal=len(t["folds"]),charging_a=len(af),charging_b=b["actual_model_fits"]+b["actual_calibrator_fits"])
    require(list(counts.values())==[4,22,8,12,1,3],"component count")
    return dict(status="PASS_SCOPED_RECEIPT_RECONCILIATION",fit_calls=counts,total_fit_calls=sum(counts.values()),estimator_fit_calls=sum(counts.values())-2,platt_fit_calls=2,explicit_declared_group_checks=len(full),aggregate_only_inverter_fits=len(iv),thermal_group_counts_only=len(t["folds"]),charging_b_temporal_roles=True,charging_b_calibration_boundary_excluded=excluded,charging_b_test_rows_on_known_posts=155841,historical_fit_attested=False,physical_identity_verified=False,raw_replayed=False,scientific_acceptance=False)

def run(root=ROOT):return reconcile({k:read(root,k) for k in PINS})

if __name__=="__main__":print(json.dumps(run(),indent=2))
