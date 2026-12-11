"""Label-blind clock collision census; never repairs or imputes original records."""
import argparse,collections,json,math
from pathlib import Path
import openpyxl
from audit_autosun_session_inventory import HEADER,stamp
from audit_autosun_v3_payload import require
import audit_autosun_prefix_clock as source

def audit(p):
    groups={};qc=collections.Counter();offsets=collections.Counter()
    w=openpyxl.load_workbook(p,read_only=True,data_only=True,keep_links=False)
    try:
        for sh in w:
            it=sh.iter_rows(values_only=True);require(tuple(next(it))==HEADER,"schema")
            for row in it:
                if not any(v is not None for v in row):continue
                qc["rows"]+=1
                start,end=stamp(row[2]),stamp(row[3])
                if row[1] is None or start is None or end is None:qc["invalid_clock_or_id"]+=1;continue
                sec=(end-start).total_seconds()
                if not math.isfinite(sec) or sec<0:qc["invalid_elapsed"]+=1;continue
                dur=row[5]
                if isinstance(dur,(int,float)) and not isinstance(dur,bool) and math.isfinite(dur):
                    err=dur*60-sec
                    for name,limit in (("1s",1),("10s",10),("30s",30),("60s",60),("120s",120),("300s",300)):
                        offsets[name]+=int(abs(err)<=limit)
                    qc["duration_compared"]+=1
                k=(type(row[1]).__name__,str(row[1]))
                # Compare observed channels 6..12, separate cumulative fields; no label.
                sig=tuple(row[6:13]); context=tuple(row[4:6])
                g=groups.setdefault(k,{})
                old=g.get(sec)
                if old is None:g[sec]=[sig,context,1,False,False]
                else:
                    old[2]+=1;old[3]|=sig!=old[0];old[4]|=context!=old[1]
            print("scanned",sh.title,qc["rows"],flush=True)
    finally:w.close()
    for g in groups.values():
        d=[v for v in g.values() if v[2]>1]
        qc["transactions_with_collisions"]+=int(bool(d))
        qc["transactions_with_conflicting_signals"]+=int(any(v[3] for v in d))
        qc["transactions_with_identical_signals_only"]+=int(bool(d) and not any(v[3] for v in d))
        qc["colliding_clock_groups"]+=len(d)
        for v in d:
            qc["extra_records_at_same_clock"]+=v[2]-1
            qc["conflicting_signal_groups"]+=int(v[3])
            qc["identical_signal_groups"]+=int(not v[3])
            qc["identical_signal_and_cumulative_groups"]+=int(not v[3] and not v[4])
    require(qc["rows"]==1556000,"source row count")
    return dict(status="AUTOSUN_CLOCK_COLLISION_CENSUS",transactions=len(groups),qc=dict(qc),absolute_duration_timestamp_agreement_counts=dict(offsets),cause_confirmed=False,records_modified=False,receipt_clock_verified=False,model_scored=False,scientific_acceptance=False)
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
    source.audit=audit;z=source.run()
    with args.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
