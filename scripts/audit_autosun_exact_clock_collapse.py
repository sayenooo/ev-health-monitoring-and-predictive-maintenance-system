"""Label-blind sensitivity to exact same-clock collapse; not a live or outcome evaluation."""
import argparse, collections, json, math
from pathlib import Path
import openpyxl
from audit_autosun_session_inventory import HEADER, stamp
from audit_autosun_v3_payload import require
import audit_autosun_prefix_clock as source

def finite(v):
    return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)

def add(points, sec, signature):
    # Identical observed numeric channels, cumulative fields and static context.
    # Row ID and outcome label intentionally excluded.
    old=points.get(sec)
    if old is None:
        points[sec]=[signature,1,False]
    else:
        old[1]+=1
        old[2]|=signature!=old[0]

def qualify(points, issue, collapse, bad_start=False):
    pref=sorted((t,v) for t,v in points.items() if t<=issue)
    if bad_start:return "start_conflict"
    if not pref:return "no_observed_prefix"
    n=len(pref) if collapse else sum(v[1] for _,v in pref)
    if n<3:return "fewer_than_three"
    if collapse:
        if any(v[2] for _,v in pref):return "conflicting_prefix_clock"
    elif any(v[1]>1 for _,v in pref):return "duplicate_prefix_clock"
    # Signature corresponds to source columns 4..14; original finite guard uses 6,8,9,10.
    if not all(all(finite(v[0][k]) for k in (2,4,5,6)) for _,v in pref):return "nonfinite_prefix"
    tt=[t for t,_ in pref]
    if issue-tt[-1]>120 or any(b-a>120 for a,b in zip(tt,tt[1:])):return "stale_or_gap"
    return "sample_time_only_candidate"

def self_test():
    s=(0,0,30,0,400,20,8,25,25,"LFP","owner")
    p={}
    for t in (60,180,300):add(p,t,s)
    assert qualify(p,300,False)==qualify(p,300,True)=="sample_time_only_candidate"
    add(p,180,s)
    assert qualify(p,300,False)=="duplicate_prefix_clock"
    assert qualify(p,300,True)=="sample_time_only_candidate"
    add(p,360,s);add(p,360,s[:-1]+("different",))
    assert qualify(p,300,True)=="sample_time_only_candidate"
    add(p,180,s[:-1]+("different",))
    assert qualify(p,300,True)=="conflicting_prefix_clock"
    q={};add(q,300,s);add(q,300,s);add(q,300,s)
    assert qualify(q,300,True)=="fewer_than_three"
    assert qualify(q,300,False)=="duplicate_prefix_clock"
    assert qualify(p,300,True,True)=="start_conflict"
    q={};bad=s[:2]+(None,)+s[3:]
    for t in (60,180,300):add(q,t,bad)
    assert qualify(q,300,True)=="nonfinite_prefix"
    q={}; 
    for t in (0,60,120):add(q,t,s)
    assert qualify(q,300,True)=="stale_or_gap"
    print("8 synthetic guard scenarios passed",flush=True)

def audit(path):
    groups={};qc=collections.Counter()
    w=openpyxl.load_workbook(path,read_only=True,data_only=True,keep_links=False)
    try:
        for sh in w:
            it=sh.iter_rows(values_only=True);require(tuple(next(it))==HEADER,"schema")
            for row in it:
                if not any(v is not None for v in row):continue
                qc["rows"]+=1
                start,end=stamp(row[2]),stamp(row[3])
                if row[1] is None or start is None or end is None:qc["invalid_id_or_clock"]+=1;continue
                if (start.tzinfo is None)!=(end.tzinfo is None):qc["mixed_zone"]+=1;continue
                sec=(end-start).total_seconds()
                if not math.isfinite(sec) or sec<0:qc["negative_or_invalid_elapsed"]+=1;continue
                key=(type(row[1]).__name__,str(row[1]))
                g=groups.setdefault(key,dict(start=start,bad_start=False,points={}))
                g["bad_start"] |= start!=g["start"]
                add(g["points"],sec,tuple(row[4:15]))
            print("scanned",sh.title,qc["rows"],flush=True)
    finally:w.close()
    result={str(m):{"strict":collections.Counter(),"collapse":collections.Counter(),"transition":collections.Counter()} for m in (5,10,15)}
    for g in groups.values():
        p=g["points"]
        qc["colliding_groups"]+=sum(v[1]>1 for v in p.values())
        qc["conflicting_context_or_signal_groups"]+=sum(v[2] for v in p.values())
        qc["extra_exact_clock_records"]+=sum(v[1]-1 for v in p.values() if not v[2])
        for m,d in result.items():
            issue=int(m)*60
            a=qualify(p,issue,False,g["bad_start"]);b=qualify(p,issue,True,g["bad_start"])
            d["strict"][a]+=1;d["collapse"][b]+=1
            d["transition"][a+" -> "+b]+=1
            require(a!="sample_time_only_candidate" or b==a,"strict candidate lost")
    require(qc["rows"]==1556000 and len(groups)==31448,"pinned source counts")
    for m,expected in (("5",21255),("10",20055),("15",19109)):
        d=result[m]
        require(d["strict"]["sample_time_only_candidate"]==expected,"strict parity "+m)
        require(sum(d["transition"].values())==len(groups),"transition denominator")
    return dict(status="AUTOSUN_EXACT_CLOCK_COLLAPSE_SENSITIVITY",transactions=len(groups),qc=dict(qc),
        landmarks=result,strict_reference_parity=True,label_used=False,source_modified=False,
        receipt_clock_verified=False,activity_confirmed=False,compatible_termination_target_verified=False,
        model_scored=False,scientific_acceptance=False)

if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--output",type=Path);parser.add_argument("--self-test",action="store_true");args=parser.parse_args()
    self_test()
    if not args.self_test:
        require(args.output is not None,"output required")
        source.audit=audit;z=source.run()
        with args.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
        print(json.dumps(z,indent=2,allow_nan=False),flush=True)
