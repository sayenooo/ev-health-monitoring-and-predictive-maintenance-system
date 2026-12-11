"""Sample-time-only feasibility, not a live risk estimate. Ignore labels entirely."""
import argparse,collections,hashlib,json,math,tempfile
from pathlib import Path
import openpyxl
from audit_autosun_v3_payload import API,PINS,request,require
from audit_autosun_session_inventory import HEADER,stamp

def audit(p):
    groups={};qc=collections.Counter();owners=collections.Counter()
    w=openpyxl.load_workbook(p,read_only=True,data_only=True,keep_links=False)
    try:
        for s in w:
            it=s.iter_rows(values_only=True);require(tuple(next(it))==HEADER,"schema")
            for row in it:
                if not any(v is not None for v in row):continue
                qc["rows"]+=1
                key=row[1];start,end=stamp(row[2]),stamp(row[3])
                if key is None or start is None or end is None:qc["invalid_id_or_clock"]+=1;continue
                if (start.tzinfo is None)!=(end.tzinfo is None):qc["mixed_zone"]+=1;continue
                sec=(end-start).total_seconds()
                if not math.isfinite(sec) or sec<0:qc["negative_or_invalid_elapsed"]+=1;continue
                qc["naive_clock_rows"]+=int(start.tzinfo is None)
                duration=row[5]
                if isinstance(duration,(float,int)) and not isinstance(duration,bool) and math.isfinite(duration):
                    qc["duration_compared"]+=1
                    qc["duration_within_60s"]+=int(abs(duration*60-sec)<=60)
                else:qc["duration_invalid"]+=1
                vals=[row[k] for k in (6,8,9,10)]
                finite=all(isinstance(v,(float,int)) and not isinstance(v,bool) and math.isfinite(v) for v in vals)
                g=groups.setdefault((type(key).__name__,str(key)),dict(start=start,owners=set(),points=[],bad_start=False))
                g["bad_start"] |= start!=g["start"]
                g["owners"].add(str(row[14]))
                g["points"].append((sec,finite))
            print("scanned",s.title,qc["rows"],flush=True)
    finally:w.close()
    result={str(m):collections.Counter() for m in (5,10,15)}
    for g in groups.values():
        owners[len(g["owners"])]+=1
        p=sorted(g["points"])
        times=[t for t,_ in p]
        duplicate=len(times)!=len(set(times))
        qc["transactions_duplicate_sample_time"]+=int(duplicate)
        qc["transactions_start_conflict"]+=int(g["bad_start"])
        for m,c in result.items():
            issue=int(m)*60
            # Never use future points to qualify a prefix. No activity assertion.
            pref=[(t,v) for t,v in p if t<=issue]
            c["transactions"]+=1
            if g["bad_start"]:c["start_conflict"]+=1;continue
            if not pref:c["no_observed_prefix"]+=1;continue
            if len(pref)<3:c["fewer_than_three"]+=1;continue
            tt=[t for t,_ in pref]
            if len(tt)!=len(set(tt)):c["duplicate_prefix_clock"]+=1;continue
            if not all(v for _,v in pref):c["nonfinite_prefix"]+=1;continue
            if issue-tt[-1]>120 or any(b-a>120 for a,b in zip(tt,tt[1:])):c["stale_or_gap"]+=1;continue
            c["sample_time_only_candidate"]+=1
            c["last_sample_exactly_at_landmark"]+=int(tt[-1]==issue)
    require(qc["rows"]==1556000,"unexpected original row count")
    return dict(status="AUTOSUN_SAMPLE_CLOCK_PREFIX_FEASIBILITY",transactions=len(groups),qc=dict(qc),
        owner_count_distribution=dict(owners),landmarks={k:dict(v) for k,v in result.items()},
        label_read_for_scoring=False,receipt_clock_verified=False,activity_confirmed=False,
        measurement_units_verified=False,compatible_termination_target_verified=False,model_scored=False,scientific_acceptance=False)
def run():
    name="processed_data.xlsx";fid,size,sha=PINS[name]
    with request(API) as f:raw=f.read(8*1024**2+1)
    require(len(raw)<=8*1024**2,"metadata budget")
    e=next(x for x in json.loads(raw) if x["filename"]==name);c=e["content_details"]
    require(e["id"]==fid and e["size"]==size and c["sha256_hash"]==sha,"source pin")
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/name;h=hashlib.sha256();n=0
        with request(c["download_url"]) as f,p.open("xb") as w:
            while chunk:=f.read(1024**2):
                n+=len(chunk);require(n<=size,"size limit");h.update(chunk);w.write(chunk)
        require(n==size and h.hexdigest()==sha,"source digest")
        z=audit(p)
    return dict(source_sha256=sha,**z)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();z=run()
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
