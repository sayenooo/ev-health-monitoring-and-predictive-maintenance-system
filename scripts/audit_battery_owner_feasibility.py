"""Private owner-side Battery A readiness census, not admission or scoring."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from preflight_external_ev_cohort import unique_json_object, reject_json_constant

FIELDS={"role","ev","pack","identity_linked","prior_comparison_complete","input_mapping_verified",
        "permission_reviewed","issue","first_measured","last_measured","last_received",
        "cutoff","outcome","evidence","event_earliest","event_latest","followup"}
BOOLS={"identity_linked","prior_comparison_complete","input_mapping_verified","permission_reviewed"}
ROLES={"external","exposed"}
EVIDENCE={"independent_repair","teardown","reference_test","documented_engineer","alarm_only","unknown"}
OUTCOMES={"fault","control","unknown"}
def stamp(x):
    if not isinstance(x,str):raise ValueError("clock")
    t=datetime.fromisoformat(x.replace("Z","+00:00"))
    if t.utcoffset() is None:raise ValueError("timezone")
    return t.astimezone(timezone.utc)
def optional(x):return None if x is None else stamp(x)
def key(x):
    if not isinstance(x,str) or not x.strip() or len(x)>256:raise ValueError("identity")
    return x
def census(rows,horizon_seconds):
    if type(horizon_seconds) is not int or not 0<horizon_seconds<=366*86400:raise ValueError("horizon")
    qc=Counter(); groups={k:defaultdict(set) for k in ("ev","pack")}
    candidates=[]; external_ev=Counter(); external_pack=Counter()
    for row in rows:
        qc["input_rows"]+=1
        try:
            if not isinstance(row,dict) or set(row)!=FIELDS or row["role"] not in ROLES:raise ValueError("schema")
            ev,pack=key(row["ev"]),key(row["pack"])
            role=row["role"]
            if any(type(row[k]) is not bool for k in BOOLS):raise ValueError("claim")
            # Include identity in overlap checks before assessing temporal eligibility.
            groups["ev"][ev].add(role);groups["pack"][pack].add(role)
            if role=="exposed":
                qc["exposed_rows"]+=1
                if not row["identity_linked"]:
                    qc["exposed_identity_unconfirmed"]+=1
                continue
            external_ev[ev]+=1;external_pack[pack]+=1
            if row["outcome"] not in OUTCOMES or row["evidence"] not in EVIDENCE:raise ValueError("outcome")
            issue,first,last,received,cutoff=(stamp(row[k]) for k in ("issue","first_measured","last_measured","last_received","cutoff"))
            e0,e1,follow=(optional(row[k]) for k in ("event_earliest","event_latest","followup"))
            end=issue+timedelta(seconds=horizon_seconds)
            blockers=set()
            for k in BOOLS:
                if not row[k]:blockers.add(k+"_unconfirmed")
            if not first<=last<=received<=issue<=cutoff:blockers.add("noncausal_summary_clock")
            if cutoff<end:blockers.add("incomplete_horizon")
            if row["outcome"]=="fault":
                if row["evidence"] not in {"independent_repair","teardown","reference_test","documented_engineer"}:
                    blockers.add("fault_evidence_unconfirmed")
                if e0 is None or e1 is None or not issue<e0<=e1<=end<=cutoff:
                    blockers.add("fault_interval_not_within_future_horizon")
            elif row["outcome"]=="control":
                if follow is None or not end<=follow<=cutoff or e0 is not None or e1 is not None:
                    blockers.add("control_followup_unconfirmed")
                if row["evidence"] not in {"independent_repair","teardown","reference_test","documented_engineer"}:
                    blockers.add("control_evidence_unconfirmed")
            else:blockers.add("unknown_outcome")
            candidates.append((ev,pack,row["outcome"],blockers))
        except (TypeError,ValueError,KeyError,OverflowError,AttributeError):
            qc["invalid_rows"]+=1
    overlaps={k:sum(v==ROLES for v in g.values()) for k,g in groups.items()}
    counts=Counter(); reasons=Counter()
    # Unparseable rows or unresolved exposed identities can hide overlaps.
    # Quarantine otherwise eligible summaries until the whole private inventory is reviewed.
    inventory_clean=not (qc["invalid_rows"] or qc["exposed_identity_unconfirmed"])
    for ev,pack,outcome,blockers in candidates:
        if not inventory_clean:blockers.add("inventory_integrity_unresolved")
        if external_ev[ev]!=1 or external_pack[pack]!=1:blockers.add("nonunique_external_asset")
        if groups["ev"][ev]==ROLES or groups["pack"][pack]==ROLES:blockers.add("exposed_asset_overlap")
        counts["candidate_rows"]+=1
        if blockers:
            counts["blocked_rows"]+=1
            reasons.update(blockers)
        else:counts["ready_"+outcome]+=1
    sample_floor=counts["ready_fault"]>=3 and counts["ready_control"]>=10
    return {"status":"OWNER_CENSUS_ONLY","horizon_seconds":horizon_seconds,
        "qc":dict(qc),"counts":{k:counts[k] for k in ("candidate_rows","blocked_rows","ready_fault","ready_control")},
        "blocker_counts":dict(reasons),"known_role_overlap_counts":overlaps,
        "historical_sample_floor_overall_only":sample_floor,
        "private_inventory_structurally_clean":inventory_clean,
        "requires_manual_review":True,"raw_rows_emitted":False,"model_scored":False,
        "actual_permission_verified":False,"physical_identity_verified":False,
        "adjudication_verified":False,"feature_mapping_verified":False,
        "independent_ev_acceptance":False,"scientific_acceptance":False}

def fixture(ev="e1",pack="p1",outcome="fault",role="external"):
    return dict(role=role,ev=ev,pack=pack,identity_linked=True,prior_comparison_complete=True,
        input_mapping_verified=True,permission_reviewed=True,issue="2025-01-01T00:10:00Z",
        first_measured="2025-01-01T00:00:00Z",last_measured="2025-01-01T00:09:00Z",
        last_received="2025-01-01T00:09:30Z",cutoff="2025-01-01T02:00:00Z",outcome=outcome,
        evidence="documented_engineer",event_earliest="2025-01-01T00:20:00Z" if outcome=="fault" else None,
        event_latest="2025-01-01T00:21:00Z" if outcome=="fault" else None,
        followup="2025-01-01T02:00:00Z" if outcome=="control" else None)
def self_test():
    h=3600;a=fixture();b=fixture("e2","p2","control")
    z=census([a,b],h);assert z["counts"]["ready_fault"]==z["counts"]["ready_control"]==1
    assert not z["historical_sample_floor_overall_only"]
    assert census([a,fixture("e3","p1",role="exposed")],h)["blocker_counts"]["exposed_asset_overlap"]==1
    assert census([a,a],h)["blocker_counts"]["nonunique_external_asset"]==2
    assert census([{**a,"last_received":"2025-01-01T00:11:00Z"}],h)["blocker_counts"]["noncausal_summary_clock"]==1
    assert census([{**a,"event_earliest":"2025-01-01T00:09:00Z"}],h)["counts"]["ready_fault"]==0
    assert census([{**b,"followup":None}],h)["counts"]["ready_control"]==0
    assert census([{**a,"evidence":"alarm_only"}],h)["counts"]["ready_fault"]==0
    assert census([{**a,"prior_comparison_complete":False}],h)["counts"]["ready_fault"]==0
    assert census([{**a,"issue":"2025-01-01T00:10:00"}],h)["qc"]["invalid_rows"]==1
    assert all(not z[k] for k in ("raw_rows_emitted","model_scored","actual_permission_verified","physical_identity_verified","scientific_acceptance"))
    bad={**fixture("e9","p9",role="exposed"),"pack":None}
    z=census([a,b,bad],h)
    assert z["counts"]["ready_fault"]==z["counts"]["ready_control"]==0 and z["blocker_counts"]["inventory_integrity_unresolved"]==2
    bad={**fixture("e9","p9",role="exposed"),"identity_linked":False}
    z=census([a,b,bad],h)
    assert not z["private_inventory_structurally_clean"] and z["counts"]["blocked_rows"]==2
    bad={**a,"issue":"invalid"}
    z=census([b,bad],h)
    assert z["counts"]["ready_control"]==0 and z["qc"]["invalid_rows"]==1
    rows=[fixture("ef"+str(i),"pf"+str(i)) for i in range(3)]+[fixture("ec"+str(i),"pc"+str(i),"control") for i in range(10)]
    assert census(rows,h)["historical_sample_floor_overall_only"] and not census(rows+[bad],h)["historical_sample_floor_overall_only"]
    return {"status":"SYNTHETIC_GUARDS_PASS","real_owner_data_read":False,"scientific_acceptance":False,"checks":14}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path);p.add_argument("--horizon-seconds",type=int)
    p.add_argument("--self-test",action="store_true");p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if a.self_test==bool(a.input):p.error("choose exactly one mode")
    if a.self_test:
        report=self_test()
    else:
        if a.horizon_seconds is None:p.error("predeclare horizon")
        if a.input.resolve()==a.output.resolve():p.error("output must be separate")
        with a.input.open(encoding="utf-8") as f:
            rows=(json.loads(line,object_pairs_hook=unique_json_object,parse_constant=reject_json_constant) for line in f if line.strip())
            report=census(rows,a.horizon_seconds)
    with a.output.open("x",encoding="utf-8") as f:json.dump(report,f,indent=2,sort_keys=True,allow_nan=False)
    print(report["status"])
if __name__=="__main__":
    main()
