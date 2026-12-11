"""Fail-closed consistency guard for the dated aggregate receipt snapshot.
Checks retained metadata, not the historical execution itself or new scientific acceptance.
"""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SNAP="reports/current_evidence_snapshot_20261211.json"

def require(ok,message):
    if not ok: raise ValueError(message)

def audit(root=ROOT):
    root=Path(root)
    s=json.loads((root/SNAP).read_text())
    r={}
    for path,expected in s["source_git_blobs"].items():
        raw=(root/path).read_bytes()
        require(hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==expected,"receipt changed: "+path)
        v=json.loads(raw);v=v.get("result",v)
        require(v["scientific_acceptance"] is False,"unapproved scientific claim: "+path)
        r[Path(path).name]=v
    def get(name):return r[name+"_20261211.json"]
    n=get("nasa_prospective_fit_receipts");m=get("motor_prospective_fit_receipts")
    i=get("inverter_prospective_fit_receipts");t=get("thermal_prospective_fit_receipts")
    a=get("charging_a_prospective_fit_receipts");b=get("charging_b_prospective_fit_receipts")
    def actual(x):
        return x["actual_fit_invoked"] is True and x["group_overlap"] is False and x["historical_fit_attested"] is False and x["scientific_acceptance"] is False
    require(all(actual(x) and x["artifact_verified_in_execution"] for x in n["receipts"]),"NASA scope")
    require(all(actual(x["initial_fit"]) and actual(x["final_refit"]) and not x["heldout_scoring_executed"] for x in m["receipts"]),"Motor scope")
    require(all(x["artifact_verified_in_execution"] for x in t["folds"]),"Thermal artifact")
    require(all(x["baseline_calibration"]["budget_met"] for x in a["folds"]),"Charging A calibration")
    counts=dict(battery=len(n["receipts"]),motor=2*len(m["receipts"]),inverter=sum(len(x["fits"]) for x in i["results"]),thermal=len(t["folds"]),charging=a["actual_model_fits"]+b["actual_model_fits"]+b["actual_calibrator_fits"])
    require(counts==s["fit_calls"] and sum(counts.values())==s["fit_calls_total"]==50,"fit count")
    require(b["actual_calibrator_fits"]==s["charging_calibrator_fit_calls_included"]==2,"calibrator count")
    for v in (n,m,i,t,a,b):require(v["historical_artifacts_replaced"] is False,"historical model replaced")
    au=get("autosun_duplicate_clocks");kr=get("korean_charging_public_release");sf=get("sfu_public_sessions")
    require(au["row_counts"]["repeated_clock_row_instances"]==au["row_counts"]["same_payload_as_first_instances"],"Autosun duplicate payload")
    require(s["autosun"]==dict(sessions=au["transactions"],clean_sensitivity=au["transaction_counts"]["sensitivity_clean_transactions"],prefixes=[au["prefixes"][str(x)]["sensitivity_usable"] for x in (5,10,15)]),"Autosun summary")
    require(s["korean"]==dict(rows=kr["rows"],charger_ids=kr["distinct_charger_ids"],technical_outcome=kr["public_schema_has_technical_termination"]),"Korean summary")
    require(s["sfu"]==dict(rows=sf["counts"]["rows"],station_ids=sf["distinct_station_ids"],alarm_payload=sf["alarm_payload_acquired"]),"SFU summary")
    require(au["technical_termination_available"] is False and kr["public_schema_has_technical_termination"] is False and sf["termination_target_available"] is False,"target scope")
    require(s["scientific_acceptance"] is False and s["independent_cohort_admitted"] is False,"scope")
    # All current entry points must explicitly reference the single dated snapshot.
    for path in ("README.md","docs/BDAPP_FINAL_RESEARCH_REPORT_20261201.md","docs/BDAPP_DEFENSE_OUTLINE_20261201.md"):
        require("current_evidence_snapshot_20261211.json" in (root/path).read_text(),"missing evidence link: "+path)
    return dict(status="PASS_SCOPED",retained_receipts=len(r),fit_calls=counts,total=50,checked_document_links=3,scientific_acceptance=False,historical_reexecution=False)
if __name__=="__main__":print(json.dumps(audit(),indent=2))
