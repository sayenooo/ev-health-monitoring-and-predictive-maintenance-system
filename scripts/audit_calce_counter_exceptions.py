"""Investigate previously registered CALCE exceptions; descriptive only."""
import argparse
import json
from pathlib import Path
import zipfile
import numpy as np
import pandas as pd
from audit_calce_full_chronology import PINS
from audit_calce_primary_capacity import sha_file,MAX_WORKBOOK,MAX_TOTAL
from audit_calce_duplicate_content import read_table
from audit_calce_discharge_counter import COLS,require

def interval_summary(a):
    t,i,v,c=a.T
    dt=np.diff(t)
    integ=-(i[:-1]+i[1:])*.5*dt/3600
    delta=np.diff(c)
    residual=integ-delta
    j=int(np.argmax(np.abs(residual)))
    return dict(samples=len(t),duration_s=float(t[-1]-t[0]),
        integrated_ah=float(integ.sum()),counter_delta_ah=float(delta.sum()),
        residual_ah=float(residual.sum()),median_dt_s=float(np.median(dt)),
        max_dt_s=float(dt.max()),max_interval_index=j,
        max_interval_residual_ah=float(residual[j]),remaining_residual_ah=float(residual.sum()-residual[j]),
        interval_dt_s=float(dt[j]),interval_current_a=[float(i[j]),float(i[j+1])],
        interval_voltage_v=[float(v[j]),float(v[j+1])],
        interval_counter_change_ah=float(delta[j]),interval_integral_ah=float(integ[j]),
        interval_fraction_abs_residual=float(abs(residual[j])/max(abs(residual.sum()),1e-15)),
        diagnostic_rectangular_left_ah=float(-i[j]*dt[j]/3600),
        diagnostic_rectangular_right_ah=float(-i[j+1]*dt[j]/3600))
def inspect(path,cell):
    pin,count=PINS[cell];require(sha_file(path)==pin,"source pin")
    anomalies=[];outside=[];cycles=0
    with zipfile.ZipFile(path) as z:
        ms=[m for m in z.infolist() if not m.is_dir() and Path(m.filename).suffix.lower() in (".xls",".xlsx")]
        require(len(ms)==count and len({m.filename for m in ms})==count,"inventory")
        require(all(m.file_size<=MAX_WORKBOOK for m in ms) and sum(m.file_size for m in ms)<=MAX_TOTAL,"archive budget")
        for m in ms:
            d,_=read_table(z,m)
            d.columns=[str(k).strip() for k in d.columns]
            require(set(COLS)<=set(d.columns) and not d.columns.duplicated().any(),"columns")
            d=d[COLS].apply(pd.to_numeric,errors="coerce")
            for cyc,g in d.groupby("Cycle_Index",sort=False):
                s=g[g.Step_Index==7];a=s[COLS[2:]].to_numpy(float)
                if len(a)>=2 and np.isfinite(a).all() and np.all(np.diff(a[:,0])>0) and a[:,1].mean()<0 and np.all(np.diff(a[:,3])>=-1e-9):
                    cycles+=1
                    q=interval_summary(a)
                    if abs(q["residual_ah"])>.001:
                        anomalies.append(dict(workbook=m.filename,local_cycle=int(cyc),**q))
                for idx in g.index[(g.Step_Index!=7)&(g["Current(A)"]<-.01)]:
                    pos=d.index.get_loc(idx)
                    # Keep adjacent observed points, not interpolated values.
                    context=d.iloc[max(0,pos-2):pos+3][COLS]
                    require(np.isfinite(context.to_numpy(float)).all(),"nonfinite anomaly context")
                    outside.append(dict(workbook=m.filename,local_cycle=int(cyc),row_position=int(pos),
                        step=int(d.loc[idx,"Step_Index"]),current_a=float(d.loc[idx,"Current(A)"]),
                        same_step_negative_rows=int(((g.Step_Index==d.loc[idx,"Step_Index"])&(g["Current(A)"]<-.01)).sum()),
                        context_columns=COLS,context_values=context.to_numpy(float).tolist()))
    expected={35:(932,1,0),36:(973,0,1)}
    require((cycles,len(anomalies),len(outside))==expected[cell],"previous exception inventory mismatch")
    return dict(status="CALCE_COUNTER_EXCEPTION_LOCALIZATION",cell=cell,archive_sha256=pin,
        compared_cycles=cycles,counter_exceptions=anomalies,negative_current_outside_step7=outside,
        root_cause_confirmed=False,alternative_extraction_selected=False,historical_data_modified=False,model_scored=False,scientific_acceptance=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--archive",type=Path,required=True);p.add_argument("--cell",type=int,choices=[35,36],required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();z=inspect(a.archive,a.cell)
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
