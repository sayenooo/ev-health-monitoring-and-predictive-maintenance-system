"""Check defense navigation, frozen PPTX bytes and later evidence arithmetic; no new replay."""
from pathlib import Path
import hashlib,json,re
from collections import Counter
from urllib.parse import unquote

ROOT=Path(__file__).resolve().parents[1]
def load(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def require(ok,message):
    if not ok:raise ValueError(message)
def close(a,b):return abs(a-b)<1e-12
def main():
    pub=load("reports/defense_binary_publication_20261211.json")
    blob=(ROOT/pub["artifact_path"]).read_bytes()
    require(len(blob)==pub["size_bytes"] and hashlib.sha256(blob).hexdigest()==pub["sha256"],"deck SHA256/size")
    require(hashlib.sha1(b"blob "+str(len(blob)).encode()+b"\0"+blob).hexdigest()==pub["git_blob_sha1"],"deck Git blob")
    require(pub["planned_total_seconds"]==600 and pub["slide_xml_count"]==10,"deck scope")
    own=load("reports/p01_battery_owner_inventory_integrity_20261212.json")
    require(own["checks"]==14 and own["real_owner_data_read"] is False and own["scientific_acceptance"] is False,"owner scope")
    pur=load("reports/p01_purdue_supplement_mapping_20261212.json")
    require({(x["vehicles"],x["faulty"],x["windows"]) for x in pur["corpora"]}=={(347,55,700582),(464,48,1278277)} and pur["new_independent_cohort_admitted"] is False,"Purdue scope")
    therm=load("reports/p07_mcmaster_warning_policy_20261212.json")
    q=therm["policies"]["either"]
    require((q["tp"],q["fn"],q["fp"],q["tn"])==(33,3,30,3339),"thermal counts")
    require(close(q["recall"],33/36) and close(q["fpr"],30/3369) and q["observed_first_crossing_count"]==3,"thermal metrics")
    require(all(therm[k] is False for k in ("physical_fault_events_verified","model_promoted","oem_threshold_verified","independent_field_validation")),"thermal scope")
    ch=load("reports/p08_autosun_threshold_transfer_20261212.json")
    for m,counts in (("5",(650,514,1972,17319)),("10",(498,361,1874,16737)),("15",(420,279,1793,15989))):
        p=ch["landmarks"][m]["summary"]["measured_prefix"]["test_at_calibrated_threshold"]
        tp,fn,fp,tn=counts
        require(tuple(p[k] for k in ("tp","fn","fp","tn"))==counts and close(p["recall"],tp/(tp+fn)) and close(p["fpr"],fp/(fp+tn)),"charging "+m)
        require(p["meets_numeric_goals"] is False and p["recall"]<.7 and p["fpr"]>.1,"charging goals "+m)
    require(all(ch[k] is False for k in ("charging_b_original_target_validated","independent_network_validated","model_promoted","verified_event_time","verified_receipt_clock")),"charging scope")
    ledger=(ROOT/"docs/BDAPP_P0_P3_STATUS_20261211.md").read_text()
    statuses=Counter(x.split("|")[3].strip() for x in ledger.splitlines() if re.match(r"\| P0\.\d+ \|",x))
    require(statuses==Counter(PARTIAL=6,WAITING_ACCESS=2,NOT_ACCEPTED=1,DONE_REVIEW=1),"P0 statuses")
    docs=["docs/BDAPP_DEFENSE_RESEARCH_ADDENDUM_20261212.md","docs/BDAPP_SUBMISSION_GUIDE.md"]
    n=0
    for path in docs:
        f=ROOT/path
        for target in re.findall(r"\]\(([^)]+)\)",f.read_text(encoding="utf-8")):
            if target.startswith(("https://","http://","#")):continue
            p=(f.parent/unquote(target.split("#",1)[0])).resolve()
            require(p.is_relative_to(ROOT) and p.exists(),"missing local link "+target)
            n+=1
    for path in ("README.md","docs/BDAPP_FINAL_RESEARCH_REPORT_20261201.md","docs/BDAPP_DEFENSE_REHEARSAL_SCRIPT_20261211.md"):
        require("BDAPP_DEFENSE_RESEARCH_ADDENDUM_20261212.md" in (ROOT/path).read_text(encoding="utf-8"),"missing addendum link "+path)
    print(json.dumps(dict(status="PASS_SCOPED",local_links_checked=n,deck_sha256=pub["sha256"],p0_statuses=dict(statuses),owner_synthetic_checks=14,thermal_positive_windows=36,thermal_crossings=3,charging_operating_points_passing=0,new_replay=False,scientific_acceptance=False),sort_keys=True))
if __name__=="__main__":
    main()
