"""Synthetic source-admission contract, not an authorization or real-source audit."""
import argparse, collections, datetime as dt, hashlib, json, math
from pathlib import Path
from audit_ocpp_synthetic_lifecycle import utc

REQUIRED=("academic_permission","source_provenance","physical_identity_mapping","network_provenance",
          "receipt_clock_semantics","stop_code_mapping","complete_followup","active_state_evidence",
          "sampling_and_control_selection")
def manifest_missing(evidence):
    # A reference is only an input to human review, not proof of authenticity.
    return [k for k in REQUIRED if not isinstance(evidence.get(k),str) or not evidence[k].strip()]

def cross_capture(records):
    """Normalized synthetic records; physical IDs must come from verified owner mapping."""
    seen=collections.defaultdict(set); groups=collections.defaultdict(set)
    networks=collections.defaultdict(set); intervals=collections.defaultdict(list); missing=0
    for r in records:
        cap,post,vehicle,network=(r.get(k) for k in ("capture","physical_post","physical_vehicle","network"))
        if not all(isinstance(x,str) and x.strip() for x in (cap,post,vehicle,network)):
            missing+=1;continue
        start,end=utc(r["start"]),utc(r["end"])
        if end<=start:raise ValueError("invalid interval")
        # Independent of capture and local transaction ID, conservative exact identity.
        digest=hashlib.sha256(json.dumps([post,vehicle,start.isoformat(),end.isoformat()],
                 separators=(",",":")).encode()).hexdigest()
        seen[digest].add(cap)
        for kind,key in (("post",post),("vehicle",vehicle)):
            groups[(kind,key)].add(cap)
            intervals[(kind,key)].append((start,end,cap))
        networks[network].add(cap)
    overlap=0
    for items in intervals.values():
        max_end={}
        for start,end,cap in sorted(items):
            if any(c!=cap and t>start for c,t in max_end.items()):overlap+=1
            max_end[cap]=max(max_end.get(cap,end),end)
    return dict(missing_identity_records=missing,
      exact_session_cross_capture_groups=sum(len(v)>1 for v in seen.values()),
      shared_physical_post_groups=sum(k[0]=="post" and len(v)>1 for k,v in groups.items()),
      shared_physical_vehicle_groups=sum(k[0]=="vehicle" and len(v)>1 for k,v in groups.items()),
      shared_network_groups=sum(len(v)>1 for v in networks.values()),
      cross_capture_interval_overlap_events=overlap)

def prefix(start,landmark,samples):
    start=utc(start); issue=start+dt.timedelta(minutes=landmark)
    p={};late=0;invalid=0;conflict=False
    for r in samples:
        try:
            t=utc(r["sample"])
            # Never allow a future sample to influence the prefix.
            if t>issue:continue
            if t<start:raise ValueError("pre-start sample")
            receipt=utc(r["receipt"])
            if receipt<t:raise ValueError("receipt precedes sample")
            if receipt>issue:late+=1;continue
            v=tuple(r[k] for k in ("current_A","voltage_V","power_W"))
            if not all(type(x) in (float,int) and math.isfinite(x) for x in v):raise ValueError("channel")
            if t in p and p[t]!=v:conflict=True
            p[t]=v
        except (KeyError,ValueError,TypeError,OverflowError):invalid+=1
    times=sorted(p)
    good=not invalid and not conflict and len(times)>=3
    if good:
        good=(times[0]-start).total_seconds()<=120 and (issue-times[-1]).total_seconds()<=120 and all((b-a).total_seconds()<=120 for a,b in zip(times,times[1:]))
    return dict(eligible=bool(good),distinct_available_samples=len(times),late_excluded=late,invalid=invalid,conflict=conflict)

def decision(evidence,overlap,capture_clear,receipt_prefix,active_confirmed):
    blockers=manifest_missing(evidence)
    for k,v in overlap.items():
        if v:blockers.append(k)
    if not capture_clear:blockers.append("capture_quality")
    if not receipt_prefix:blockers.append("receipt_prefix")
    if not active_confirmed:blockers.append("active_at_landmark")
    # Even synthetic inputs with all structural gates clear cannot authorize actual data.
    return dict(blockers=sorted(set(blockers)),structurally_ready_for_review=not blockers,
                real_source_authorized=False,scientific_acceptance=False)

def self_test():
    checks=[]
    def check(name,v):
        if not v:raise AssertionError(name)
        checks.append(name)
    def row(cap="a",p="p",v="v",n="n",start="2025-01-01T00:00:00Z",end="2025-01-01T00:20:00Z"):
        return dict(capture=cap,physical_post=p,physical_vehicle=v,network=n,start=start,end=end)
    a=row();b=row("b","q","w","m");clear=cross_capture([a,b])
    check("disjoint_synthetic_groups",not any(clear.values()))
    x=cross_capture([a,row("b")])
    check("duplicate_session_across_captures",x["exact_session_cross_capture_groups"]==1)
    check("shared_post",x["shared_physical_post_groups"]==1)
    check("shared_vehicle",x["shared_physical_vehicle_groups"]==1)
    check("shared_network",x["shared_network_groups"]==1)
    check("overlapping_intervals",x["cross_capture_interval_overlap_events"]==2)
    check("same_network_different_objects",cross_capture([a,row("b","q","w")])["shared_network_groups"]==1)
    check("missing_mapping",cross_capture([row(p="")])["missing_identity_records"]==1)
    def sample(m,receipt=None,current=10):
        t=f"2025-01-01T00:{m:02}:00Z"
        return dict(sample=t,receipt=receipt or t,current_A=current,voltage_V=400,power_W=4000)
    s=[sample(1),sample(3),sample(5)]
    check("received_prefix",prefix(a["start"],5,s)["eligible"])
    check("late_sample_excluded",not prefix(a["start"],5,s[:2]+[sample(5,"2025-01-01T00:06:00Z")])["eligible"])
    check("missing_receipt_blocks",not prefix(a["start"],5,s[:2]+[dict(s[2],receipt=None)])["eligible"])
    check("impossible_receipt_blocks",not prefix(a["start"],5,s[:2]+[sample(5,"2025-01-01T00:04:00Z")])["eligible"])
    check("future_sample_invariance",prefix(a["start"],5,s+[sample(6)])==prefix(a["start"],5,s))
    check("same_clock_conflict",not prefix(a["start"],5,s+[sample(3,current=20)])["eligible"])
    check("identical_repeat_not_extra",prefix(a["start"],5,s+[s[1]])["distinct_available_samples"]==3)
    check("initial_gap_rejected",not prefix(a["start"],10,[sample(5),sample(7),sample(9)])["eligible"])
    evidence={k:"synthetic fixture reference" for k in REQUIRED}
    check("missing_evidence_blocks",not decision({},clear,True,True,True)["structurally_ready_for_review"])
    check("shared_identity_blocks",not decision(evidence,x,True,True,True)["structurally_ready_for_review"])
    check("unknown_activity_blocks",not decision(evidence,clear,True,True,False)["structurally_ready_for_review"])
    check("bad_capture_blocks",not decision(evidence,clear,False,True,True)["structurally_ready_for_review"])
    check("late_prefix_blocks",not decision(evidence,clear,True,False,True)["structurally_ready_for_review"])
    d=decision(evidence,clear,True,True,True)
    check("structural_pass_not_authorization",d["structurally_ready_for_review"] and not d["real_source_authorized"] and not d["scientific_acceptance"])
    return dict(status="OCPP_SYNTHETIC_ADMISSION_GUARDS",passed=len(checks),checks=checks,
                required_evidence=list(REQUIRED),real_payload_read=False,real_sessions_scored=0,scientific_acceptance=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();z=self_test()
    with a.output.open("x") as f:json.dump(z,f,indent=2)
    print("RECEIPT_JSON="+json.dumps(z,separators=(",",":")),flush=True)
