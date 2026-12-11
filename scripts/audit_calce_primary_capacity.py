"""CALCE historical extraction parity, not corrected capacity or new model training.

Reproduce upstream notebook cells 2–4, frozen revision
1b0ca73a27f967356c8f2e416500fe5756c7a92c. Never extract paths from ZIP.
Report chronology ambiguities and QC explicitly; no silent deduplication.
"""
import argparse
from collections import Counter
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import zipfile
import numpy as np
import pandas as pd

CELLS=tuple(f"CS2-{n}" for n in range(33,39))
REFERENCE_BLOB="9941f8f388c16e2f67f8c7f0cb9f08ad04ac0dae"
REFERENCE_SHA="1c3e223055a3a1b934d0c3403d7b65f257ad48d35fb9b312b8dbdd8bc2502245"
REQUIRED=["Cycle_Index","Step_Index","Current(A)","Test_Time(s)","Voltage(V)"]
KEYS=REQUIRED[:4]
TOL_AH=1e-9
MAX_WORKBOOK=256*1024**2
MAX_TOTAL=8*1024**3

def sha_file(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(4*1024**2),b""):h.update(chunk)
    return h.hexdigest()

def read_reference(path,cell):
    raw=path.read_bytes()
    blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if blob!=REFERENCE_BLOB or hashlib.sha256(raw).hexdigest()!=REFERENCE_SHA:
        raise ValueError("historical CALCE CSV identity mismatch")
    d=pd.read_csv(io.BytesIO(raw))
    if len(d)!=5662 or set(d.battery_id)!=set(CELLS) or d.duplicated(["battery_id","cycle_number"]).any():
        raise ValueError("historical inventory mismatch")
    return d.loc[d.battery_id==cell,["cycle_number","discharge_capacity_Ah"]].copy()

def extract_cycles(raw,offset,qc):
    raw=raw.copy()
    raw.columns=[str(c).strip() for c in raw.columns]
    if not set(REQUIRED)<=set(raw.columns):
        qc["missing_columns"]+=1
        return [],offset
    if raw.columns.duplicated().any():raise ValueError("duplicate columns")
    raw[REQUIRED]=raw[REQUIRED].apply(pd.to_numeric,errors="coerce")
    qc["input_rows"]+=len(raw)
    valid=raw.dropna(subset=KEYS)
    qc["dropped_missing_key_rows"]+=len(raw)-len(valid)
    if not np.isfinite(valid[KEYS].to_numpy(float)).all():raise ValueError("nonfinite cycle inputs")
    if not np.equal(valid.Cycle_Index,np.floor(valid.Cycle_Index)).all():raise ValueError("noninteger cycle")
    records=[]
    for local,g in valid.groupby("Cycle_Index",sort=True):
        qc["local_cycles"]+=1
        d=g[g.Step_Index==7]
        if len(d)<2:
            qc["too_few_points"]+=1
            continue
        t=d["Test_Time(s)"].to_numpy(float)
        qc["cycles_with_nonincreasing_raw_step_time"]+=int(np.any(np.diff(t)<=0))
        d=d.sort_values("Test_Time(s)")
        t=d["Test_Time(s)"].to_numpy(float)
        i=d["Current(A)"].to_numpy(float)
        if i.mean()>=0:
            qc["wrong_sign"]+=1
            continue
        qc["cycles_with_positive_step7_current"]+=int(np.any(i>0))
        qc["cycles_with_duplicate_step_time"]+=int(np.any(np.diff(t)==0))
        q=abs(float(np.sum((i[:-1]+i[1:])/2*np.diff(t))/3600))
        if q<=0:
            qc["zero_capacity"]+=1
            continue
        records.append((offset+int(local),q))
    if len(valid):offset+=int(valid.Cycle_Index.max())
    return records,offset

def compare(records,ref):
    d=pd.DataFrame(records,columns=["cycle_number","reconstructed_ah"])
    duplicate_keys=int(d.cycle_number.duplicated(keep=False).sum())
    if duplicate_keys:
        return dict(reconstructed_rows=len(d),historical_rows=len(ref),duplicate_reconstructed_keys=duplicate_keys,capacity_parity=False)
    joined=ref.merge(d,on="cycle_number",how="outer",indicator=True,validate="one_to_one")
    m=joined[joined._merge=="both"]
    err=np.abs(m.discharge_capacity_Ah-m.reconstructed_ah)
    missing=int((joined._merge=="left_only").sum())
    extra=int((joined._merge=="right_only").sum())
    return dict(reconstructed_rows=len(d),historical_rows=len(ref),duplicate_reconstructed_keys=0,
        matched_cycle_keys=len(m),missing_historical_keys=missing,extra_reconstructed_keys=extra,
        matched_within_tolerance=int((err<=TOL_AH).sum()),max_abs_difference_ah=float(err.max()) if len(err) else None,
        mean_abs_difference_ah=float(err.mean()) if len(err) else None,
        capacity_parity=bool(not missing and not extra and len(m)>0 and (err<=TOL_AH).all()))

def audit(archive,reference,cell):
    ref=read_reference(reference,cell)
    qc=Counter()
    files=[]
    seen=set()
    total=0
    records=[]
    with zipfile.ZipFile(archive) as z:
        for member in z.infolist():
            if member.is_dir() or PurePosixPath(member.filename).suffix.lower() not in (".xlsx",".xls"):continue
            if member.file_size>MAX_WORKBOOK:raise ValueError("workbook exceeds size limit")
            total+=member.file_size
            if total>MAX_TOTAL:raise ValueError("uncompressed archive exceeds limit")
            raw=z.read(member)
            h=hashlib.sha256(raw).hexdigest()
            qc["identical_workbook_byte_repeats"]+=int(h in seen)
            seen.add(h)
            try:
                with pd.ExcelFile(io.BytesIO(raw)) as excel:
                    sheet=next(s for s in excel.sheet_names if s.lower().startswith("channel"))
                    dates=pd.to_datetime(pd.read_excel(excel,sheet_name=sheet,usecols=["Date_Time"])["Date_Time"],errors="coerce").dropna()
                    if not len(dates):raise ValueError("no valid file date")
                    date=dates.iloc[0]
            except Exception as exc:
                qc["date_or_sheet_read_failure"]+=1
                print("workbook date/sheet failure",member.filename,type(exc).__name__,flush=True)
                continue
            files.append((date,member.filename,member,h,sheet))
        if not files:raise ValueError("no readable CALCE workbooks")
        qc["same_start_date_workbooks"]=len(files)-len({x[0] for x in files})
        offset=0
        # Original notebook does not specify tie order; deterministic path tie break.
        for date,name,member,h,sheet in sorted(files,key=lambda x:(x[0],x[1])):
            with pd.ExcelFile(io.BytesIO(z.read(member))) as excel:
                raw=pd.read_excel(excel,sheet_name=sheet)
            rows,offset=extract_cycles(raw,offset,qc)
            records.extend(rows)
            print("processed",cell,name,len(rows),flush=True)
    comparison=compare(records,ref)
    complete=not any(qc[k] for k in ("date_or_sheet_read_failure","missing_columns","same_start_date_workbooks"))
    return dict(status="CALCE_HISTORICAL_EXTRACTION_PARITY_AUDIT",cell=cell,archive_bytes=archive.stat().st_size,
        archive_sha256=sha_file(archive),source_url=f"https://web.calce.umd.edu/batteries/data/{cell.replace('-','_')}.zip",
        publisher_hash_previously_pinned=False,reference_sha256=REFERENCE_SHA,tolerance_ah=TOL_AH,
        workbooks_read=len(files),workbook_inventory_complete=complete,qc=dict(qc),comparison=comparison,
        scoped_parity=bool(complete and comparison["capacity_parity"]),
        model_retrained=False,physical_pack_validation=False,scientific_acceptance=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive",type=Path,required=True)
    p.add_argument("--reference",type=Path,required=True)
    p.add_argument("--cell",choices=CELLS,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    report=audit(a.archive,a.reference,a.cell)
    with a.output.open("x") as f:json.dump(report,f,indent=2,allow_nan=False)
    print(json.dumps(report,indent=2,allow_nan=False),flush=True)
