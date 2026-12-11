"""Retrospective source census, not a target or model evaluation."""
import argparse, collections, datetime, hashlib, json, math, tempfile
from pathlib import Path
import openpyxl
from audit_autosun_v3_payload import API,PINS,request,require

HEADER=("id","transaction_id","begin_time","end_time","total_charging_kwh","total_charging_min","current_soc","current_energy_meter_value","chargingv","charginga","out_power","charging_gun_temperature1","charging_gun_temperature2","types","class_judge","label")
def stamp(v):
    if isinstance(v,datetime.datetime):return v
    if isinstance(v,str):
        try:return datetime.datetime.fromisoformat(v.strip())
        except ValueError:return None
    return None
def canonical(v):
    if isinstance(v,(datetime.datetime,datetime.date,datetime.time)):return v.isoformat()
    if isinstance(v,float) and not math.isfinite(v):return str(v)
    return v
def census(p):
    w=openpyxl.load_workbook(p,read_only=True,data_only=True,keep_links=False)
    sessions={};qc=collections.Counter();sheets={};label_counts=collections.Counter()
    try:
        for sh in w:
            it=sh.iter_rows(values_only=True);require(tuple(next(it))==HEADER,"schema mismatch")
            n=0
            for row in it:
                if not any(v is not None for v in row):qc["empty_rows"]+=1;continue
                require(len(row)==16,"unexpected row width");n+=1
                key=row[1]
                if key is None or str(key).strip()=="":qc["missing_transaction_id"]+=1;continue
                key=(type(key).__name__,str(key))
                s=sessions.setdefault(key,dict(n=0,begin=None,end=None,begin_changed=False,end_changed=False,first_label=row[15],label_changed=False,first_duration=row[5],duration_changed=False,sheets=set(),h=hashlib.sha256()))
                start,end=stamp(row[2]),stamp(row[3]);qc["unparsed_begin"]+=int(start is None);qc["unparsed_end"]+=int(end is None)
                if s["n"]==0:s["begin"]=start;s["end"]=end
                else:
                    s["begin_changed"] |= start!=s["begin"];s["end_changed"] |= end!=s["end"]
                    s["label_changed"] |= row[15]!=s["first_label"]
                    s["duration_changed"] |= row[5]!=s["first_duration"]
                s["n"]+=1;s["sheets"].add(sh.title)
                raw=json.dumps([canonical(v) for v in row],ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()
                s["h"].update(len(raw).to_bytes(8,"little"));s["h"].update(raw)
                qc["missing_id"]+=int(row[0] is None)
                for idx,name in [(6,"soc"),(7,"meter"),(8,"voltage"),(9,"current"),(10,"power"),(11,"gun_temp1"),(12,"gun_temp2")]:
                    v=row[idx]
                    qc["invalid_"+name]+=int(not isinstance(v,(float,int)) or isinstance(v,bool) or not math.isfinite(v))
            sheets[sh.title]=n;print("scanned_sheet",p.name,sh.title,n,flush=True)
    finally:w.close()
    for s in sessions.values():
        label_counts[str(s["first_label"])[:80]]+=1
        s["h"]=s["h"].hexdigest()
    return dict(rows=sum(sheets.values()),sheet_rows=sheets,transactions=len(sessions),qc=dict(qc),
        transaction_multiple_sheets=sum(len(s["sheets"])>1 for s in sessions.values()),
        transactions_begin_varies=sum(s["begin_changed"] for s in sessions.values()),
        transactions_end_varies=sum(s["end_changed"] for s in sessions.values()),
        transactions_duration_varies=sum(s["duration_changed"] for s in sessions.values()),
        transactions_label_varies=sum(s["label_changed"] for s in sessions.values()),
        first_label_counts=dict(label_counts),record_count_min=min(s["n"] for s in sessions.values()),
        record_count_max=max(s["n"] for s in sessions.values())),sessions
def run():
    with request(API) as f:raw=f.read(8*1024**2+1)
    require(len(raw)<=8*1024**2,"metadata budget")
    files={x["filename"]:x for x in json.loads(raw)};out={};groups={}
    with tempfile.TemporaryDirectory() as d:
        for name,(fid,size,sha) in PINS.items():
            if not name.endswith(".xlsx"):continue
            e=files[name];c=e["content_details"];require(e["id"]==fid and e["size"]==size and c["sha256_hash"]==sha,"metadata pin")
            p=Path(d)/name;h=hashlib.sha256();n=0
            with request(c["download_url"]) as f,p.open("xb") as w:
                while chunk:=f.read(1024**2):
                    n+=len(chunk);require(n<=size,"size bound");h.update(chunk);w.write(chunk)
            require(n==size and h.hexdigest()==sha,"payload mismatch")
            out[name],groups[name]=census(p);p.unlink()
    a=groups["processed_data.xlsx"];b=groups["processed_data_longer_than_30.xlsx"];common=set(a)&set(b)
    return dict(status="AUTOSUN_SESSION_INVENTORY",files=out,
        subset_comparison=dict(common_transactions=len(common),only_full=len(set(a)-set(b)),only_long=len(set(b)-set(a)),
            common_exact_ordered_row_digest_matches=sum(a[k]["h"]==b[k]["h"] for k in common),
            common_equal_record_counts=sum(a[k]["n"]==b[k]["n"] for k in common)),
        timestamps_semantically_verified=False,actual_sample_clock_verified=False,receipt_clock_verified=False,
        compatible_termination_target_verified=False,independent_network_verified=False,model_scored=False,scientific_acceptance=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();z=run()
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
