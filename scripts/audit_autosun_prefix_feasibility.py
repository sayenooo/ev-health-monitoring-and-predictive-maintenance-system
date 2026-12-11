"""Full Autosun v3 session inventory, label constancy, and causal prefix feasibility.
Aggregate only. Released sample clocks are not receipt clocks or termination times.
No model fitting, target substitution, or independent cohort admission.
"""
import argparse,collections,datetime,hashlib,json,math,tempfile,urllib.request,zipfile
from pathlib import Path
import openpyxl

BASE="https://data.mendeley.com/public-files/datasets/c7gg94tmvz/files/"
FILES={
"processed_data.xlsx":("662879c2-cd93-4fad-81c3-c2c1e5412c9e",116643732,"e4dff6c568a0031188e964ddf63abdcfaefff15f3f0406638b7dd7b180f01ff1"),
"Readme.txt":("77179ce8-2b20-465e-888b-901e8acbfc55",2250,"0a535074de55e4d10592266fbbce588132d37f60ba5192b6b6812e0b128115b2")}
EXPECTED={"id","transaction_id","begin_time","end_time","total_charging_kwh","total_charging_min","current_soc","current_energy_meter_value","chargingv","charginga","out_power","charging_gun_temperature1","charging_gun_temperature2","types","class_judge","label"}
SIGNALS=["current_soc","chargingv","charginga","out_power"]
LANDMARKS=(5,10,15)
def require(ok,msg):
    if not ok:raise ValueError(msg)
def download(name,dest):
    fid,size,sha=FILES[name];h=hashlib.sha256();n=0
    with urllib.request.urlopen(urllib.request.Request(BASE+fid+"/file_downloaded",headers={"User-Agent":"HealthCar academic audit","Accept-Encoding":"identity"}),timeout=120) as src,dest.open("xb") as dst:
        while True:
            b=src.read(1024**2)
            if not b:break
            n+=len(b);require(n<=size,"download too large");h.update(b);dst.write(b)
    require(n==size and h.hexdigest()==sha,"publisher pin mismatch")
def clock(v):
    if isinstance(v,datetime.datetime):return v
    if isinstance(v,str):
        try:return datetime.datetime.fromisoformat(v.strip())
        except ValueError:return None
    return None
def finite(v):
    try:return math.isfinite(float(v))
    except (TypeError,ValueError,OverflowError):return False

def main(out):
    with tempfile.TemporaryDirectory(prefix="autosun-schema-") as tmp:
        p=Path(tmp)/"processed_data.xlsx";readme=Path(tmp)/"Readme.txt"
        download(p.name,p);download(readme.name,readme)
        with zipfile.ZipFile(p) as z:require(z.testzip() is None,"CRC")
        wb=openpyxl.load_workbook(p,read_only=True,data_only=True)
        groups={};counts=collections.Counter();owners=collections.Counter();missing=collections.Counter();sheets=[];ids=set()
        for ws in wb:
            it=ws.values;header=[str(v).strip() for v in next(it)]
            require(len(header)==16 and set(header)==EXPECTED,"unexpected header "+repr(header))
            index={k:i for i,k in enumerate(header)};n=0
            for row in it:
                n+=1;counts["rows"]+=1
                get=lambda k:row[index[k]]
                for k in EXPECTED:
                    if get(k) is None:missing[k]+=1
                ident=get("id")
                if ident is None:counts["missing_sample_id"]+=1
                elif ident in ids:counts["duplicate_sample_id_instances"]+=1
                else:ids.add(ident)
                trans=get("transaction_id");owner=get("class_judge")
                if trans is None or owner is None:
                    counts["missing_transaction_or_owner"]+=1;continue
                # Transaction IDs might be reused across owners. Keep a source-scoped composite key.
                key=(str(owner),str(trans))
                g=groups.setdefault(key,dict(n=0,labels=set(),starts=set(),times=set(),last=None,backsteps=0,dups=0,bad_time=0,mins=None,maxs=None,prefix={m:set() for m in LANDMARKS}))
                g["n"]+=1;owners[str(owner)]+=1
                lab=get("label")
                if lab in (0,1,"0","1"):g["labels"].add(int(lab))
                else:counts["invalid_label_rows"]+=1;g["labels"].add("invalid")
                start=clock(get("begin_time"));stamp=clock(get("end_time"))
                if start is None or stamp is None:
                    counts["unparsed_clock_rows"]+=1;g["bad_time"]+=1;continue
                g["starts"].add(start)
                try:elapsed=(stamp-start).total_seconds()
                except TypeError:counts["incompatible_clock_rows"]+=1;g["bad_time"]+=1;continue
                if elapsed<0:
                    counts["negative_elapsed_rows"]+=1;g["bad_time"]+=1;continue
                if stamp in g["times"]:g["dups"]+=1
                if g["last"] is not None and stamp<g["last"]:g["backsteps"]+=1
                g["times"].add(stamp);g["last"]=stamp
                g["mins"]=elapsed if g["mins"] is None else min(g["mins"],elapsed)
                g["maxs"]=elapsed if g["maxs"] is None else max(g["maxs"],elapsed)
                if all(finite(get(k)) for k in SIGNALS):
                    for m in LANDMARKS:
                        if 0<=elapsed<=m*60:g["prefix"][m].add(elapsed)
                else:counts["missing_or_nonfinite_signal_rows"]+=1
            sheets.append(dict(sheet=ws.title,rows=n,columns=header));print("SHEET_COMPLETE",ws.title,n,flush=True)
        wb.close()
        trans_owners=collections.defaultdict(set)
        for owner,trans in groups:trans_owners[trans].add(owner)
        clean=[];labels=collections.Counter()
        for g in groups.values():
            if g["labels"] in ({0},{1}):labels[str(next(iter(g["labels"])))]+=1
            else:labels["mixed_or_invalid"]+=1
            if len(g["starts"])!=1:counts["multiple_or_missing_begin_times"]+=1
            if g["dups"]:counts["sessions_duplicate_sampling_clock"]+=1
            if g["backsteps"]:counts["sessions_nonmonotonic_file_order"]+=1
            if g["bad_time"]:counts["sessions_bad_clock"]+=1
            if g["labels"] in ({0},{1}) and len(g["starts"])==1 and not g["dups"] and not g["bad_time"] and g["maxs"] is not None:clean.append(g)
        prefixes={}
        for m in LANDMARKS:
            # This is retrospective observed-through-landmark, NOT prospective known-active or fault-free status.
            eligible=[g for g in clean if g["maxs"]>=m*60]
            complete=[]
            for g in eligible:
                ts=sorted(g["prefix"][m])
                if len(ts)>=3 and ts[0]<=120 and m*60-ts[-1]<=120 and max(b-a for a,b in zip(ts,ts[1:]))<=120:complete.append(g)
            prefixes[str(m)]=dict(observed_through_landmark=len(eligible),usable_signal_prefix=len(complete),
                released_session_label_positive=sum(g["labels"]=={1} for g in complete),
                released_session_label_negative=sum(g["labels"]=={0} for g in complete),
                no_prospective_technical_termination_target=True)
        result=dict(source="Autosun v3 full workbook",source_sha256=FILES[p.name][2],readme_sha256=FILES[readme.name][2],
            sheets=sheets,counts=dict(counts),missing_cells=dict(missing),source_scoped_transactions=len(groups),distinct_transaction_ids=len(trans_owners),
            transaction_ids_shared_across_owners=sum(len(v)>1 for v in trans_owners.values()),owner_count=len(owners),
            session_label_counts=dict(labels),clean_clock_constant_label_sessions=len(clean),prefix_feasibility=prefixes,
            clock_semantics="end_time is sample time, not actual termination; retrospective observed-through-landmark only",
            stable_vehicle_identity_verified=False,station_identity_verified=False,technical_end_cause_available=False,actual_receipt_clock_available=False,
            model_fitted=False,independent_cohort_admitted=False,scientific_acceptance=False)
        with out.open("x") as f:json.dump(result,f,indent=2,allow_nan=False)
        print(json.dumps(result,indent=2,allow_nan=False),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);main(p.parse_args().output)
