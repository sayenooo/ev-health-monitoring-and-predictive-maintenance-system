"""Exact parsed Channel-table duplicate audit on pinned CALCE archives.

Compare every workbook within each selected archive, not just equal dates.
Equality refers to pandas-parsed values and row/column order, not XLSX bytes.
Use identical table hashes as candidates, then verify exact equality.
No model fitting, no historical outcome-based file selection, no replacement.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import io
import json
from pathlib import Path
import zipfile
import pandas as pd
from audit_calce_primary_capacity import sha_file, MAX_WORKBOOK, MAX_TOTAL, extract_cycles
from audit_calce_cs2_35_chronology import PINS

def table_digest(d):
    h=hashlib.sha256()
    h.update(json.dumps([list(map(str,d.columns)),list(map(str,d.dtypes)),list(d.shape)],separators=(",",":")).encode())
    h.update(pd.util.hash_pandas_object(d,index=False).to_numpy(dtype="<u8").tobytes())
    return h.hexdigest()

def read_table(z,m):
    raw=z.read(m)
    with pd.ExcelFile(io.BytesIO(raw)) as excel:
        sheet=next(s for s in excel.sheet_names if s.lower().startswith("channel"))
        d=pd.read_excel(excel,sheet_name=sheet)
    if d.columns.duplicated().any():raise ValueError("duplicate columns")
    return d,hashlib.sha256(raw).hexdigest()

def audit(path,cell):
    pin,expected=PINS[cell]
    if sha_file(path)!=pin:raise ValueError("source bytes changed")
    with zipfile.ZipFile(path) as z:
        members=[m for m in z.infolist() if not m.is_dir() and Path(m.filename).suffix.lower() in (".xls",".xlsx")]
        if len(members)!=expected or len({m.filename for m in members})!=len(members):
            raise ValueError("unexpected workbook inventory")
        if any(m.file_size>MAX_WORKBOOK for m in members) or sum(m.file_size for m in members)>MAX_TOTAL:
            raise ValueError("archive bounds exceeded")
        groups=defaultdict(list)
        starts=defaultdict(list)
        for m in members:
            d,raw_hash=read_table(z,m)
            date=pd.to_datetime(d["Date_Time"],errors="coerce").dropna()
            if date.empty:raise ValueError("missing date")
            starts[date.iloc[0].isoformat()].append(m.filename)
            groups[table_digest(d)].append((m,raw_hash))
        duplicates=[]
        excess_rows=excess_capacity=0
        for digest,items in sorted(groups.items()):
            if len(items)<2:continue
            a,_=read_table(z,items[0][0])
            for m,_ in items[1:]:
                other,_=read_table(z,m)
                if not a.equals(other):raise ValueError("hash collision or unequal content")
            q=Counter()
            capacities,_=extract_cycles(a,0,q)
            extra=len(items)-1
            excess_rows+=extra*len(a)
            excess_capacity+=extra*len(capacities)
            duplicates.append(dict(workbooks=[m.filename for m,_ in items],workbook_sha256=[h for _,h in items],
                parsed_table_sha256=digest,exact_parsed_values_equal=True,rows_per_copy=len(a),
                columns=len(a.columns),capacity_records_per_copy=len(capacities),
                excess_rows=extra*len(a),excess_capacity_records=extra*len(capacities)))
        return dict(status="CALCE_CHANNEL_DUPLICATE_CONTENT_DIAGNOSTIC",cell=cell,archive_sha256=pin,
            workbook_count=len(members),exact_duplicate_groups=duplicates,
            same_start_date_groups=[v for v in starts.values() if len(v)>1],
            excess_parsed_rows=excess_rows,excess_historical_extraction_records=excess_capacity,
            all_workbooks_screened=True,physical_measurement_identity_adjudicated=False,
            chronology_gate_cleared=False,historical_csv_modified=False,model_retrained=False,
            scientific_acceptance=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path)
    p.add_argument("--cell",choices=tuple(PINS),required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    report=audit(a.archive,a.cell)
    with a.output.open("x") as f:json.dump(report,f,indent=2,allow_nan=False)
    print(json.dumps(report,indent=2,allow_nan=False),flush=True)
