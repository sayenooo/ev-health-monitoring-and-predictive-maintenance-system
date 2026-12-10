"""Archived evidence and fail-closed optional original IGBT Ridge fold bundle."""
import hashlib,json,math,os
from pathlib import Path
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
METRICS=ROOT/"reports/g5_source_scenario_20261204/inverter_heldout_metrics.json"
MANIFEST=ROOT/"components/inverter/reference/runtime_sources.json"
class InverterUnavailable(RuntimeError):pass
def finite(x):return type(x) in (float,int) and math.isfinite(x)
def predict(model,features):
    return model["intercept"]+sum(w*(x-m)/s for w,x,m,s in zip(model["weights"],features,model["mean"],model["scale"]))
@lru_cache(maxsize=1)
def bundle():
    try:
        path=os.environ["HEALTHCAR_INVERTER_BUNDLE"]
        expected=os.environ["HEALTHCAR_INVERTER_BUNDLE_SHA256"]
        with open(path,"rb") as f:raw=f.read(1_000_001)
        if len(raw)>1_000_000 or hashlib.sha256(raw).hexdigest()!=expected:raise ValueError("Bundle hash")
        b=json.loads(raw);manifest=json.loads(MANIFEST.read_text())
        if b["schema"]!="healthcar.inverter.ridge.fold1.v1" or b["source_sha256"]!=manifest["files_sha256"] or b["features"]!=manifest["features_A"]:raise ValueError("Source contract")
        m=b["model"];q=b["radius"]
        if not finite(q) or q<0 or not finite(m["intercept"]):raise ValueError("Invalid parameters")
        for k in ("weights","mean","scale"):
            if len(m[k])!=8 or not all(map(finite,m[k])):raise ValueError("Invalid parameters")
        if any(x<=0 for x in m["scale"]):raise ValueError("Invalid scale")
        origins={}
        if len(b["rows"])!=159:raise ValueError("Cohort size")
        for r in b["rows"]:
            key=r["origin_id"];x=r["features"]
            if type(key) is not int or key in origins or len(x)!=8 or not all(map(finite,x)) or not all(finite(r[k]) for k in ("observed","reference","lower","upper")):raise ValueError("Invalid row")
            p=predict(m,x)
            if not finite(p) or max(abs(p-r["reference"]),abs(p-q-r["lower"]),abs(p+q-r["upper"]))>1e-9:raise ValueError("Parity failed")
            origins[key]=r
        if sorted(origins)!=list(range(159)):raise ValueError("Origin identity")
        return m,q,origins
    except (OSError,ValueError,TypeError,KeyError,OverflowError) as e:raise InverterUnavailable("Verified original model bundle unavailable") from e
def metadata():
    try:
        m=json.loads(METRICS.read_text())
        manifest=json.loads(MANIFEST.read_text())
        if m["archive_sha256"]!=manifest["package_sha256"] or m["status"]!="archive_metrics_reproduced":raise ValueError("Evidence identity")
        try:
            _,_,origins=bundle();available=True
        except InverterUnavailable:origins={};available=False
        return {"study":"NASA IGBT four-device laboratory holdouts","source_archive_sha256":m["archive_sha256"],"archived_metrics":m["aggregates"],"heldout_devices_exceeding_budget":m["heldout_devices_exceeding_budget"],"full_g6_acceptance":False,"field_validated":False,"original_ridge_available":available,"origins":sorted(origins),"qualification":"Archived metrics are not new inference. Optional original Ridge bundle must be explicitly provisioned and SHA-pinned; no physical EV validation."}
    except (OSError,ValueError,KeyError,TypeError) as e:raise InverterUnavailable("Archived evidence unavailable") from e
def issue(payload):
    if not isinstance(payload,dict) or set(payload)!={"origin_id"} or type(payload["origin_id"]) is not int:raise ValueError("Invalid selection")
    model,q,origins=bundle()
    if payload["origin_id"] not in origins:raise ValueError("Invalid origin")
    r=origins[payload["origin_id"]];p=predict(model,r["features"])
    return {"origin_id":payload["origin_id"],"device":"Device2","task":"conditional_vce_monitoring","observed_v":r["observed"],"estimate_v":p,"lower_v":p-q,"upper_v":p+q,"review":abs(r["observed"]-p)>q,"trained_model_inference":True,"archive_parity_verified":True,"field_validated":False,"qualification":"Historical laboratory conditional Vce expectation; not fault diagnosis or future forecast."}
