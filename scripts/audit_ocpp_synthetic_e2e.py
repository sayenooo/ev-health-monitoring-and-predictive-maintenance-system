"""Synthetic end-to-end integration. No external source or real-data CLI."""
import argparse, collections, datetime as dt, json
from pathlib import Path
from audit_ocpp_synthetic_lifecycle import parse,fixture,utc,reason_family,self_test as lifecycle_test
from audit_ocpp_synthetic_admission import cross_capture,prefix,decision,REQUIRED,self_test as admission_test

def evaluate(captures,identities,receipts,active,evidence):
    records=[]; normalized=[]; quality=True; qc=collections.Counter()
    for cap,lines in captures.items():
        sessions=[]; result=parse(lines,synthetic_session_sink=sessions)
        qc.update(result["qc"])
        quality &= result["capture_quality_clear"] and bool(sessions)
        quality &= not any(result["qc"].get(k,0) for k in ("incomplete_lifecycle","invalid_or_unacked_end","ambiguous_reuse","inconsistent_meter_link","unpaired_start","quarantined_keys"))
        for s in sessions:
            key=(cap,s["charger"],s["transaction"])
            identity=identities.get(key,{})
            normalized.append(dict(capture=cap,start=s["start"].isoformat(),end=s["end"].isoformat(),
              **{k:identity.get(k) for k in ("physical_post","physical_vehicle","network")}))
            records.append((key,s))
    overlap=cross_capture(normalized);out={}
    for m in (5,10,15):
        counts=collections.Counter(); blockers=collections.Counter()
        for key,s in records:
            issue=s["start"]+dt.timedelta(minutes=m)
            if s["end"]<=issue:
                counts["ended_before_or_at_landmark"]+=1;continue
            counts["recorded_end_after_landmark"]+=1
            samples=[];conflict=False
            for ts,c,sig,conf,mid in s["samples"]:
                if ts>issue:continue
                receipt=receipts.get((key[0],s["charger"],mid))
                # A conflicting measurement received after issue is not an available feature.
                if conf and receipt is not None and utc(receipt)<=issue:conflict=True
                d=dict(sig)
                samples.append(dict(sample=ts.isoformat(),receipt=receipt,current_A=d.get("Current.Import"),
                    voltage_V=d.get("Voltage"),power_W=d.get("Power.Active.Import")))
            p=prefix(s["start"].isoformat(),m,samples)
            active_ok=False
            a=active.get((*key,m))
            if a is not None:
                try:
                    t=utc(a["sample"]);received=utc(a["receipt"])
                    active_ok=(a["state"]=="Charging" and a["connector"]==s["connector"]
                      and s["start"]<=t<=received<=issue and (issue-t).total_seconds()<=120)
                except (ValueError,TypeError,KeyError):pass
            d=decision(evidence,overlap,quality,p["eligible"] and not conflict,active_ok)
            # Unmapped outcomes never become eligible labels, even when structure passes.
            fam=reason_family(s["reason"]);counts[fam]+=1
            if d["structurally_ready_for_review"]:counts["structural_review_candidate"]+=1
            else:
                counts["blocked"]+=1;blockers.update(d["blockers"])
        out[str(m)]=dict(counts=counts,blockers=blockers)
    return dict(qc=qc,overlap=overlap,capture_quality_clear=quality,landmarks=out,
      real_source_authorized=False,training_labels_created=0,scientific_acceptance=False)

def scenario():
    captures={"a":fixture("A"),"b":fixture("B",reason="Local")}
    identities={("a","A",1):dict(physical_post="P1",physical_vehicle="V1",network="N1"),
                ("b","B",1):dict(physical_post="P2",physical_vehicle="V2",network="N2")}
    receipts={};active={}
    for cap,lines in captures.items():
        for line in lines:
            charger,raw=line.split(" : ",1); msg=json.loads(raw)
            if len(msg)==4 and msg[2]=="MeterValues":
                receipts[(cap,charger,msg[1])]=msg[3]["meterValue"][0]["timestamp"]
        for m in (5,10,15):
            t=f"2025-01-01T00:{m:02d}:00Z";charger="A" if cap=="a" else "B"
            active[(cap,charger,1,m)]=dict(sample=t,receipt=t,state="Charging",connector=1)
    return captures,identities,receipts,active,{k:"synthetic reference only" for k in REQUIRED}
def self_test():
    previous=[lifecycle_test(),admission_test()]
    checks=[]
    def check(n,ok):
        if not ok:raise AssertionError(n)
        checks.append(n)
    c,i,r,a,e=scenario()
    def go(c=c,i=i,r=r,a=a,e=e):return evaluate(c,i,r,a,e)
    z=go()
    check("regression_suites",sum(x["passed"] for x in previous)==38)
    check("raw_messages_to_two_lifecycles",z["qc"]["complete_recorded_lifecycle"]==2)
    check("three_landmarks_two_candidates",all(x["counts"]["structural_review_candidate"]==2 for x in z["landmarks"].values()))
    check("unmapped_outcomes_not_labels",z["training_labels_created"]==0)
    check("permission_missing",go(e={})["landmarks"]["5"]["counts"]["blocked"]==2)
    check("receipt_missing",go(r={})["landmarks"]["5"]["blockers"]["receipt_prefix"]==2)
    late=dict(r);late[("a","A","m5")]="2025-01-01T00:06:00Z"
    check("late_receipt",go(r=late)["landmarks"]["5"]["counts"]["blocked"]==1)
    check("activity_missing",go(a={})["landmarks"]["5"]["blockers"]["active_at_landmark"]==2)
    wrong=dict(a);wrong[("a","A",1,5)]=dict(wrong[("a","A",1,5)],connector=2)
    check("wrong_activity_connector",go(a=wrong)["landmarks"]["5"]["counts"]["blocked"]==1)
    check("identity_missing",go(i={})["overlap"]["missing_identity_records"]==2)
    shared=dict(i);shared[("b","B",1)]=i[("a","A",1)]
    check("cross_capture_duplicate",go(i=shared)["overlap"]["exact_session_cross_capture_groups"]==1)
    check("cross_capture_block",go(i=shared)["landmarks"]["5"]["counts"]["blocked"]==2)
    broken=dict(c);broken["a"]=c["a"]+["broken"]
    check("malformed_capture_blocks",go(c=broken)["landmarks"]["5"]["blockers"]["capture_quality"]==2)
    incomplete=dict(c);incomplete["a"]=fixture("A",stop=False)
    check("incomplete_capture_blocks",go(c=incomplete)["landmarks"]["5"]["counts"]["blocked"]==1)
    check("no_real_authorization",not z["real_source_authorized"] and not z["scientific_acceptance"])
    return dict(status="OCPP_SYNTHETIC_E2E",passed=len(checks),checks=checks,previous_guard_checks=38,
      synthetic_example=z,real_payload_read=False,real_sessions_scored=0,scientific_acceptance=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();z=self_test()
    with a.output.open("x") as f:json.dump(z,f,indent=2)
    print("RECEIPT_JSON="+json.dumps(z,separators=(",",":")),flush=True)
