"""Bolite pinned public-release audit. Aggregates only; not a target evaluation."""
import argparse, collections, hashlib, json, math, urllib.request
from pathlib import Path

REPO="bltrobin/Bolite-New-Energy-EV-Charging-Session-Analysis-Dataset"
REV="94dd7beed3c1228001be913db9767c1a969a4b20"
FIELDS=set("time a b c c1 c2 d e e1 e2 f f1 g h h1 i j k l m m1 n o p q q1 r r1 s t u u1 w x".split())

def get(url,limit):
    req=urllib.request.Request(url,headers={"User-Agent":"HealthCar-academic-source-audit"})
    with urllib.request.urlopen(req,timeout=60) as f:
        raw=f.read(limit+1)
    if len(raw)>limit:raise ValueError("download limit")
    return raw

def finite(v):
    return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)

def prefix(t,c,e,h,m,collapse):
    issue=m*60000
    p=[(x-t[0],a,b,d) for x,a,b,d in zip(t,c,e,h) if x-t[0]<=issue]
    if any(v[0]<0 for v in p) or any(b[0]<a[0] for a,b in zip(p,p[1:])):
        return "clock_reversal"
    seen={}
    for x,*sig in p:
        if x in seen:
            if not collapse:return "duplicate_clock"
            if seen[x]!=sig:return "conflicting_clock"
        else:seen[x]=sig
    ts=list(seen)
    if len(ts)<3:return "fewer_than_three"
    if issue-ts[-1]>120000 or any(b-a>120000 for a,b in zip(ts,ts[1:])):return "gap_or_stale"
    return "sample_clock_candidate"

def self_test():
    t=[0,120000,120000,240000,300000]; c=[1]*5
    assert prefix(t,c,c,c,5,False)=="duplicate_clock"
    assert prefix(t,c,c,c,5,True)=="sample_clock_candidate"
    d=[1,1,2,1,1]
    assert prefix(t,d,c,c,5,True)=="conflicting_clock"
    assert prefix([0,120000,60000,300000],c[:4],c[:4],c[:4],5,True)=="clock_reversal"
    assert prefix([0,0,0],c[:3],c[:3],c[:3],5,True)=="fewer_than_three"
    assert prefix([0,30000,60000],c[:3],c[:3],c[:3],5,True)=="gap_or_stale"
    assert prefix([0,120000,240000,360000,360000],d,c,c,5,True)=="sample_clock_candidate"
    print("7 guard scenarios passed",flush=True)

def audit():
    listing=json.loads(get(f"https://api.github.com/repos/{REPO}/contents/data?ref={REV}",200000))
    expected={f"data/{i:04d}.json" for i in range(39)}
    if {v["path"] for v in listing}!=expected or sum(v["size"] for v in listing)!=5482296:
        raise ValueError("release inventory mismatch")
    qc=collections.Counter(); files=[]; schemas=collections.Counter()
    landmarks={str(m):{"strict":collections.Counter(),"collapse":collections.Counter(),"transition":collections.Counter(),"observed_span_ge_landmark":0} for m in (5,10,15)}
    for f in sorted(listing,key=lambda x:x["path"]):
        raw=get(f"https://raw.githubusercontent.com/{REPO}/{REV}/{f['path']}",f["size"])
        blob=hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
        if len(raw)!=f["size"] or blob!=f["sha"]:raise ValueError("blob integrity mismatch")
        records=json.loads(raw)
        if not isinstance(records,list):raise ValueError("record format")
        files.append(dict(path=f["path"],size=len(raw),git_blob_sha1=blob,sha256=hashlib.sha256(raw).hexdigest(),sessions=len(records)))
        for rec in records:
            qc["sessions"]+=1;schemas[",".join(sorted(rec))]+=1
            if set(rec)!=FIELDS:qc["schema_mismatch"]+=1
            try:
                t,c,e,h=[json.loads(rec[k]) for k in ("d","c","e","h")]
                if not all(isinstance(a,list) for a in (t,c,e,h)):raise ValueError()
                qc["parsed"]+=1
            except (ValueError,TypeError,KeyError):
                qc["parse_failed"]+=1;continue
            if not t or not all(len(a)==len(t) for a in (c,e,h)):
                qc["unaligned_or_empty"]+=1;continue
            qc["aligned"]+=1;qc["samples"]+=len(t)
            if not all(finite(v) for a in (t,c,e,h) for v in a):
                qc["nonfinite"]+=1;continue
            qc["finite"]+=1
            seen={};dup=rev=conf=0
            for i,(x,a,b,d) in enumerate(zip(t,c,e,h)):
                if i and x<t[i-1]:rev+=1
                sig=(a,b,d)
                if x in seen:
                    dup+=1;conf+=int(seen[x]!=sig)
                else:seen[x]=sig
            qc["strict_increasing_sessions"]+=int(not dup and not rev)
            qc["duplicate_sessions"]+=int(bool(dup))
            qc["reversal_sessions"]+=int(bool(rev))
            qc["conflicting_duplicate_sessions"]+=int(bool(conf))
            qc["extra_same_clock_samples"]+=dup
            qc["conflicting_repeat_samples"]+=conf
            qc["adjacent_reversals"]+=rev
            for m in (5,10,15):
                z=landmarks[str(m)]
                z["observed_span_ge_landmark"]+=int(max(t)-t[0]>=m*60000)
                a=prefix(t,c,e,h,m,False);b=prefix(t,c,e,h,m,True)
                z["strict"][a]+=1;z["collapse"][b]+=1;z["transition"][a+" -> "+b]+=1
                if a=="sample_clock_candidate" and a!=b:raise ValueError("candidate loss")
        print("verified",f["path"],len(records),flush=True)
    if qc["sessions"]!=720:raise ValueError("unexpected session count")
    for z in landmarks.values():
        if sum(z["transition"].values())!=qc["finite"]:raise ValueError("denominator mismatch")
    return dict(status="BOLITE_SAMPLE_CLOCK_SOURCE_AUDIT",source_revision=REV,source_files=files,qc=qc,schemas=schemas,landmarks=landmarks,
      anchor="first BMS timestamp, not verified session start",source_modified=False,raw_telemetry_published=False,
      receipt_clock_verified=False,activity_confirmed=False,compatible_termination_target_verified=False,
      physical_network_independence_verified=False,model_scored=False,scientific_acceptance=False)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path);p.add_argument("--self-test",action="store_true");a=p.parse_args()
    self_test()
    if not a.self_test:
        if a.output is None:raise ValueError("output required")
        z=audit()
        with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
        print(json.dumps({k:v for k,v in z.items() if k!="source_files"},indent=2),flush=True)
