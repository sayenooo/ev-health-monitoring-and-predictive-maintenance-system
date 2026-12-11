"""Independent diagnostic of historical Step 7 extraction.
Do not select extraction policy using errors, change original data, or score models.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import zipfile
import numpy as np
import pandas as pd
from audit_calce_full_chronology import PINS
from audit_calce_primary_capacity import sha_file, MAX_WORKBOOK, MAX_TOTAL
from audit_calce_duplicate_content import read_table

COLS=["Cycle_Index","Step_Index","Test_Time(s)","Current(A)","Voltage(V)","Discharge_Capacity(Ah)"]
def require(ok,msg):
    if not ok:raise ValueError(msg)
def summary(v):
    a=np.asarray(v,float)
    return dict(n=len(a),mean=float(a.mean()) if len(a) else None,
        median=float(np.median(a)) if len(a) else None,
        maximum=float(a.max()) if len(a) else None)
def audit(path,cell):
    pin,count=PINS[cell]
    require(sha_file(path)==pin,"source pin")
    q=Counter();other=Counter();err=[];signed=[];step7_current=[];other_duration=[]
    with zipfile.ZipFile(path) as z:
        ms=[m for m in z.infolist() if not m.is_dir() and Path(m.filename).suffix.lower() in (".xls",".xlsx")]
        require(len(ms)==count and len({m.filename for m in ms})==count,"workbook count")
        require(all(m.file_size<=MAX_WORKBOOK for m in ms) and sum(m.file_size for m in ms)<=MAX_TOTAL,"archive budget")
        for m in ms:
            d,_=read_table(z,m)
            d.columns=[str(x).strip() for x in d.columns]
            require(not d.columns.duplicated().any() and set(COLS)<=set(d.columns),"source counter contract")
            d=d[COLS].apply(pd.to_numeric,errors="coerce")
            q["workbooks"]+=1;q["rows"]+=len(d)
            q["missing_cycle_rows"]+=int(d.Cycle_Index.isna().sum())
            for _,g in d.groupby("Cycle_Index",sort=False):
                q["local_cycles"]+=1
                # Descriptive row counts, not evidence of a complete discharge.
                for k,v in g.loc[(g.Step_Index!=7)&(g["Current(A)"]<-.01),"Step_Index"].value_counts().items():other[str(k)]+=int(v)
                if ((g.Step_Index!=7)&(g["Current(A)"]<-.01)).any():q["cycles_with_negative_current_outside_step7"]+=1
                s=g[g.Step_Index==7]
                a=s[COLS[2:]].to_numpy(float)
                if len(a)<2:q["too_short_step7"]+=1;continue
                if not np.isfinite(a).all():q["nonfinite_step7"]+=1;continue
                t,i,v,cap=a.T
                if np.any(np.diff(t)<=0):q["nonincreasing_step7_time"]+=1;continue
                if i.mean()>=0:q["wrong_current_sign"]+=1;continue
                integrated=-float(np.sum((i[:-1]+i[1:])*.5*np.diff(t))/3600)
                delta=float(cap[-1]-cap[0])
                if delta<0 or np.any(np.diff(cap)<-1e-9):q["counter_decrease"]+=1;continue
                if integrated<=0:q["nonpositive_integral"]+=1;continue
                q["compared_cycles"]+=1
                e=integrated-delta;err.append(abs(e));signed.append(e)
                step7_current.append(float(np.median(i)))
                q["within_1mAh"]+=int(abs(e)<=.001)
                q["within_10mAh"]+=int(abs(e)<=.01)
    require(q["workbooks"]==count,"inventory")
    return dict(status="CALCE_DISCHARGE_COUNTER_DIAGNOSTIC",cell=cell,archive_sha256=pin,
        counts=dict(q),negative_current_outside_step7_rows_by_step=dict(other),
        absolute_difference_ah=summary(err),signed_difference_ah=summary(signed),step7_median_current_a=summary(step7_current),
        counter_comparison="last minus first recorded Discharge_Capacity(Ah), same Step7 samples",
        diagnostic_only=True,counter_independent_instrument_not_established=True,
        no_policy_selection=True,historical_data_modified=False,model_scored=False,scientific_acceptance=False)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--archive",type=Path,required=True);p.add_argument("--cell",type=int,choices=PINS,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();z=audit(a.archive,a.cell)
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
