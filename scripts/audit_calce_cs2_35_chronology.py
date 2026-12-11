"""Chronology diagnostics for the tied CS2-35 workbook dates.

No capacity labels or historical CSV used to select ordering.
A date tie is unresolved unless independently supported; no gate override.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile
import pandas as pd
from audit_calce_primary_capacity import sha_file, MAX_WORKBOOK, MAX_TOTAL

PINS={"CS2-35":("84d88cb98a43c02049f16c78806a78ec19084776ea5df8a4b7c2f8f7ba4589e5",25),
      "CS2-38":("98787427c10478425efd4f54d823805724daff1d2fcbd822b3a2d7006a1051d8",28)}

def audit(path,cell="CS2-35"):
    pin,expected=PINS[cell]
    if sha_file(path)!=pin:
        raise ValueError("source bytes changed")
    rows=[]
    total=0
    with zipfile.ZipFile(path) as z:
        for m in z.infolist():
            if m.is_dir() or Path(m.filename).suffix.lower() not in (".xls",".xlsx"):
                continue
            total+=m.file_size
            if m.file_size>MAX_WORKBOOK or total>MAX_TOTAL:
                raise ValueError("archive bound exceeded")
            raw=z.read(m)
            with pd.ExcelFile(io.BytesIO(raw)) as excel:
                sheet=next(s for s in excel.sheet_names if s.lower().startswith("channel"))
                d=pd.read_excel(excel,sheet_name=sheet,usecols=["Date_Time","Cycle_Index","Step_Index","Test_Time(s)"])
            dates=pd.to_datetime(d["Date_Time"],errors="coerce")
            valid=dates.dropna()
            if valid.empty:
                raise ValueError("no valid timestamp")
            cyc=pd.to_numeric(d.Cycle_Index,errors="coerce")
            step=pd.to_numeric(d.Step_Index,errors="coerce")
            t=pd.to_numeric(d["Test_Time(s)"],errors="coerce")
            rows.append(dict(workbook=m.filename,sha256=hashlib.sha256(raw).hexdigest(),
                 first_valid_date=valid.iloc[0].isoformat(),minimum_date=valid.min().isoformat(),
                 maximum_date=valid.max().isoformat(),invalid_dates=int(dates.isna().sum()),
                 nonincreasing_date_transitions=int((valid.diff().dropna()<=pd.Timedelta(0)).sum()),
                 rows=len(d),cycle_count=int(cyc.nunique()),step7_rows=int((step==7).sum()),
                 minimum_test_time_s=float(t.min()) if t.notna().any() else None,
                 maximum_test_time_s=float(t.max()) if t.notna().any() else None))
    if len(rows)!=expected:
        raise ValueError("unexpected workbook inventory")
    tied=[r for r in rows if sum(x["first_valid_date"]==r["first_valid_date"] for x in rows)>1]
    pairs=[]
    for i,a in enumerate(tied):
        for b in tied[i+1:]:
            if a["first_valid_date"]!=b["first_valid_date"]:continue
            pairs.append(dict(left=a["workbook"],right=b["workbook"],
                date_ranges_overlap=not(a["maximum_date"]<b["minimum_date"] or b["maximum_date"]<a["minimum_date"])))
    return dict(status="CHRONOLOGY_DIAGNOSTIC_ONLY",cell=cell,archive_sha256=pin,workbook_count=len(rows),
        tied_workbooks=tied,tied_pairs=pairs,all_workbooks=sorted(rows,key=lambda r:(r["first_valid_date"],r["workbook"])),
        chronology_gate_cleared=False,capacity_outcomes_used=False,scientific_acceptance=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path)
    p.add_argument("--cell",choices=tuple(PINS),default="CS2-35")
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    result=audit(a.archive,a.cell)
    with a.output.open("x") as f:json.dump(result,f,indent=2,allow_nan=False)
    print(json.dumps(result,indent=2,allow_nan=False),flush=True)
