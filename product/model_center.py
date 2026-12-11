"""Read-only model registry; readiness derives from verified component metadata."""
from original_soh import metadata as battery, OriginalUnavailable
from original_motor import metadata as motor, MotorUnavailable
from original_inverter import metadata as inverter, InverterUnavailable
from original_thermal import metadata as thermal, ThermalUnavailable
from original_charging import metadata as charging, ChargingUnavailable
VERSION="3.9.0"
# Each record describes a research task group, not a count of individual estimators.
SPECS=(
 ("battery","Battery","NASA secondary laboratory-cell data","Iteration 15 · selected Ridge folds","SOH at +5/+10 cycles","/ml#battery-research","/api/ml/original","Laboratory cell only; no EV pack inference."),
 ("motor","Motor","PRONOSTIA accelerated bearing test","MOTOR-B · Ridge fold 2","Vibration indicator at +300 s","/ml#motor-research","/api/ml/motor","Selected Ridge underperformed persistence."),
 ("inverter","Inverter","NASA IGBT laboratory devices","Inverter execution v1 · conditional Vce + persistence","Conditional Vce; +60 s expectation","/ml#inverter-research","/api/ml/inverter","Device2 conditional Ridge requires a verified private bundle; +60 s is archive only."),
 ("thermal","Thermal","TUM · four CUPRA Born road EVs","thermal-v1 · Random Forest / persistence","Coolant inlet temperature at 10–120 s","/ml#thermal-research","/api/ml/thermal","Original models and source data not deployed; no validated overheating threshold."),
 ("charging","Charging","Controlled charging trials / Figshare charging posts","Charging A / session-risk-v1 · HGB","Current +0.1 s; reported termination within 30 min","/ml#charging-research","/api/ml/charging","Two separate tasks; no deployed original model or physical fault probability."),
)
def metric(label,value,unit,baseline=None):
    return {"label":label,"value":value,"unit":unit,"baseline":baseline}
def summarize(k,m):
    if k=="battery":
        folds=m["folds"]
        if len(folds)!=2 or not all(x["archive_parity"] is True for x in folds):raise ValueError("Parity")
        return "historical_inference", [metric(f'+{x["horizon_cycles"]} cycles MAE',x["mae_pp"],"pp",x["persistence_mae_pp"]) for x in folds],sum(x["test_windows"] for x in folds),"Historical forecast windows",m["reference_archive_sha256"],"Selected historical lab-cell folds"
    if k=="motor":
        if m["archive_parity"] is not True:raise ValueError("Parity")
        return "historical_inference",[metric("MAE (log RMS)",m["mae_log"],"log RMS",m["persistence_mae_log"])],m["test_windows"],"Historical forecast windows",m["reference_sha256"],"Selected historical bearing fold"
    if k=="inverter":
        a=m["archived_metrics"]["A"];b=m["archived_metrics"]["B"]
        return ("historical_inference" if m["original_ridge_available"] is True else "archive_only"),[metric("Monitoring MAE",a["mean_device_selected_mae"],"V"),metric("+60 s MAE",b["mean_device_selected_mae"],"V")],a["n_test_total"],"Archived monitoring captures",m["source_archive_sha256"],"Archived four-device aggregate metrics; optional Device2 inference only"
    if k=="thermal":
        t=next(x for x in m["horizons"] if x["horizon_s"]==120)
        return "archive_only",[metric("+120 s MAE",t["macro_vehicle_mae_c"],"°C",t["persistence_macro_vehicle_mae_c"]),metric("+120 s interval coverage",100*t["pooled_empirical_coverage"],"%")],m["archive_predictions"],"Archived target-eligible predictions",m["source_archive_sha256"],"Archived equal-vehicle MAE and pooled coverage"
    if k=="charging":
        a=m["current"]["metrics"];s=m["session"];h=next(x for x in s["models"] if x["model"]==s["selected_model"]);base=next(x for x in s["models"] if x["model"]=="History 30d")
        return "archive_only",[metric("A · Current MAE",a["macro_trial_mae_a"],"A",a["persistence_macro_trial_mae_a"]),metric("B · Brier",h["brier"],"score",base["brier"]),metric("B · ROC AUC",h["auc"],"score")],s["test_sessions"],"Archived session-risk test sessions",m["source_archive_sha256"],"Archived A/B metrics from separate source domains"
    raise ValueError("Unknown component")
def local_evidence(k, digest, root=None):
    """Recorded local parity, separate from live server readiness."""
    import json, math
    from pathlib import Path
    if k not in ("thermal", "charging"):
        return None
    root = Path(__file__).parent if root is None else Path(root)
    try:
        filename = {"thermal":"THERMAL_FULL_HELDOUT_20261211.json",
                    "charging":"CHARGING_FULL_HELDOUT_20261211.json"}[k]
        d = json.loads((root / filename).read_text(encoding="utf-8"))
        if d["archive_sha256"] != digest or d["field_validated"] is not False:
            return None
        if k == "thermal":
            n, delta = d["model_recomputed_rows"], d["model_max_abs_delta_c"]
            if d["heldout_parity_verified"] is not True or d["reference_consistency_pass"] is not True or d["reference_count"] != 7629 or d["cross_reference_count"] != 7629 or n != 7629:
                return None
            scope, unit = "CUP2 +120 s; prepared archived features", "°C"
        else:
            n, delta = d["checked_rows"], d["max_abs_probability_delta"]
            if d["pass_scoped"] is not True or d["reported_at_equals_end_assumed"] is not True or d["archive_rows"] != 155841 or n != 155841 or d["policy_mismatches"] != 0:
                return None
            scope, unit = "Charging B; previously seen posts; reported_at=end assumed", "probability"
        if type(n) is not int or type(delta) not in (int,float) or not math.isfinite(delta) or not 0 <= delta <= 1e-9:
            return None
        return {"status":"recorded_local_parity", "rows":n, "max_abs_delta":delta, "unit":unit,
                "scope":scope, "date":"2026-12-11", "server_inference_verified":False,
                "field_validated":False, "receipt":filename}
    except (OSError, ValueError, TypeError, KeyError, OverflowError):
        return None

def catalog(loaders=None):
    if loaders is None:loaders={"battery":battery,"motor":motor,"inverter":inverter,"thermal":thermal,"charging":charging}
    result=[]
    for k,name,source,version,task,href,endpoint,limit in SPECS:
        item={"id":k,"name":name,"source":source,"model_version":version,"task":task,"href":href,"metadata_endpoint":endpoint,"limitation":limit,"field_validated":False,"status":"unavailable","metrics":[],"evidence_count":None,"evidence_unit":None,"reference_sha256":None,"reference_scope":"Unavailable"}
        try:
            m=loaders[k]()
            if m["field_validated"] is not False:raise ValueError("Scope")
            status,metrics,n,unit,digest,scope=summarize(k,m)
            # Require an actual immutable reference identity, not a fabricated status.
            import math,re
            if not isinstance(digest,str) or not re.fullmatch(r"[0-9a-f]{64}",digest) or type(n) is not int or n<=0:raise ValueError("Reference identity")
            if any(type(x["value"]) not in (int,float) or not math.isfinite(x["value"]) or (x["baseline"] is not None and (type(x["baseline"]) not in (int,float) or not math.isfinite(x["baseline"]))) for x in metrics):raise ValueError("Metrics")
            item.update(status=status,metrics=metrics,evidence_count=n,evidence_unit=unit,reference_sha256=digest,reference_scope=scope)
            proof=local_evidence(k,digest)
            if proof is not None: item["local_verification"]=proof
        except (OriginalUnavailable,MotorUnavailable,InverterUnavailable,ThermalUnavailable,ChargingUnavailable,ValueError,KeyError,TypeError,StopIteration,IndexError,OverflowError):
            pass
        result.append(item)
    counts={k:sum(x["status"]==k for x in result) for k in ("historical_inference","archive_only","unavailable")}
    return {"schema_version":"healthcar.model_catalog.v1","product_version":VERSION,"counts":counts,"component_count":len(result),"field_validated":False,"qualification":"Readiness of selected research task groups on this server, not production deployment or physical fault validation. Metrics, sample counts, targets and units are not comparable across components. No aggregate health score.","components":result}
