"""Retrospective sensitivity to two verified duplicate CALCE Channel tables.

Rebuild historical cycle-key mapping from pinned archives before dropping a
second exact copy. Preserve original keys for paired forecast comparison.
No new model selection, fitting, calibration or replacement of historical CSV.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import zipfile
import numpy as np
import pandas as pd
from audit_calce_primary_capacity import read_reference, extract_cycles, compare, sha_file, MAX_WORKBOOK, MAX_TOTAL
from audit_calce_duplicate_content import read_table, table_digest
from audit_calce_cs2_35_chronology import PINS

ROOT=Path(__file__).resolve().parents[1]
PROTOCOL=ROOT/"components/battery/results/calce_external/protocol.json"
PROTO_BLOB="88c3e4ba96c2ef7f08b9fe962ee8aa34ff774a49"
HORIZONS=(1,5,10)
EXPECTED={1:(5626,1.1748618013386345,.910771418414504),5:(5602,1.655208961322159,.9189575151731525),10:(5572,1.9754552201016997,.9179827709978464)}

def duplicate_keys(path,reference,cell):
    pin,n=PINS[cell]
    if sha_file(path)!=pin:raise ValueError("source digest mismatch")
    ref=read_reference(reference,cell)
    with zipfile.ZipFile(path) as z:
        members=[m for m in z.infolist() if not m.is_dir() and Path(m.filename).suffix.lower() in (".xls",".xlsx")]
        if len(members)!=n or len({m.filename for m in members})!=n or any(m.file_size>MAX_WORKBOOK for m in members) or sum(m.file_size for m in members)>MAX_TOTAL:
            raise ValueError("archive inventory or bounds mismatch")
        files=[]
        for m in members:
            d,_=read_table(z,m)
            dates=pd.to_datetime(d["Date_Time"],errors="coerce").dropna()
            if dates.empty:raise ValueError("missing date")
            files.append((dates.iloc[0],m.filename,m))
        offset=0; all_rows=[]; dropped=[]; seen={}; groups=[]
        for _,name,m in sorted(files,key=lambda x:(x[0],x[1])):
            d,_=read_table(z,m)
            digest=table_digest(d)
            qc=Counter()
            rows,offset=extract_cycles(d,offset,qc)
            if qc["missing_columns"]:raise ValueError("missing columns")
            all_rows.extend(rows)
            if digest in seen:
                prev,_,=seen[digest]
                prior,_=read_table(z,prev)
                if not prior.equals(d):raise ValueError("unequal hash candidate")
                dropped.extend(k for k,_ in rows)
                groups.append(dict(kept=prev.filename,excluded=name,excluded_capacity_records=len(rows)))
            else:seen[digest]=(m,name)
        if not compare(all_rows,ref)["capacity_parity"]:raise ValueError("historical cycle mapping not reproduced")
    if len(groups)!=1 or len(dropped)!=50 or len(set(dropped))!=50:
        raise ValueError("unexpected duplicate evidence")
    return set(dropped),groups

def forecasts(d,h,radius,pradius):
    parts=[]
    for cell,g in d.groupby("battery_id",sort=True):
        g=g.sort_values("cycle_number")
        cap=g.discharge_capacity_Ah.to_numpy(float)
        keys=g.cycle_number.to_numpy(int)
        if len(g)<30 or not np.isfinite(cap).all() or (cap<=0).any() or (np.diff(keys)<=0).any():
            raise ValueError("invalid capacity series")
        s=cap/cap[0]
        # Same six-record warmup and recorded-discharge horizons as original.
        o=np.arange(5,len(s)-h)
        t=o+h
        now=s[o]
        pred=100*(now-np.clip((1-now)/np.maximum(o,1),0,.01)*h)
        true=100*s[t]; baseline=100*now
        parts.append(pd.DataFrame(dict(cell=cell,origin=keys[o],target=keys[t],truth=true,pred=pred,baseline=baseline,
            error=abs(true-pred),persistence_error=abs(true-baseline),covered=abs(true-pred)<=radius,
            persistence_covered=abs(true-baseline)<=pradius)))
    return pd.concat(parts,ignore_index=True)

def metrics(d):
    return dict(n=len(d),mae_pp=float(d.error.mean()),rmse_pp=float(np.sqrt((d.error**2).mean())),
        coverage=float(d.covered.mean()),persistence_mae_pp=float(d.persistence_error.mean()),
        persistence_coverage=float(d.persistence_covered.mean()))

def run(reference,archives):
    raw=PROTOCOL.read_bytes()
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=PROTO_BLOB:
        raise ValueError("historical source protocol changed")
    params=json.loads(raw)["source_params"]
    read_reference(reference,"CS2-35")
    old=pd.read_csv(reference)
    keep=pd.Series(True,index=old.index)
    exclusions=[]
    for cell,path in archives.items():
        keys,groups=duplicate_keys(path,reference,cell)
        mask=(old.battery_id==cell)&old.cycle_number.isin(keys)
        if int(mask.sum())!=50:raise ValueError("exclusion mapping mismatch")
        keep &= ~mask
        exclusions.append(dict(cell=cell,groups=groups,excluded_historical_cycle_keys=sorted(keys)))
    new=old[keep].copy()
    if len(old)!=5662 or len(new)!=5562:raise ValueError("unexpected cohort size")
    results=[]; per_cell=[]
    for h in HORIZONS:
        p=params[str(h)]
        if p["selected_model"]!="drift_from_origin" or p["calibration_cell"]!="B0018":
            raise ValueError("unexpected historical model")
        radius=p["source_radius_pp"]; pradius=p["persistence_radius_pp"]
        a=forecasts(old,h,radius,pradius); b=forecasts(new,h,radius,pradius)
        am=metrics(a);bm=metrics(b)
        np.testing.assert_allclose([am["n"],am["mae_pp"],am["coverage"]],EXPECTED[h],rtol=0,atol=1e-8)
        k=["cell","origin","target"]
        common=a[k].merge(b[k],on=k,validate="one_to_one")
        aa=a.merge(common,on=k,validate="one_to_one");bb=b.merge(common,on=k,validate="one_to_one")
        np.testing.assert_allclose(aa.sort_values(k).truth,bb.sort_values(k).truth,rtol=0,atol=1e-10)
        results.append(dict(horizon=h,source_interval_width_pp=2*radius,historical=am,deduplicated=bm,
           paired_historical=metrics(aa),paired_deduplicated=metrics(bb)))
        for cell in sorted(old.battery_id.unique()):
            per_cell.append(dict(horizon=h,cell=cell,historical=metrics(a[a.cell==cell]),deduplicated=metrics(b[b.cell==cell])))
    return dict(status="CALCE_DUPLICATE_SENSITIVITY_ONLY",historical_rows=len(old),deduplicated_rows=len(new),
      removed_rows=len(old)-len(new),exclusions=exclusions,source_protocol_git_blob=PROTO_BLOB,
      historical_metrics_reproduced=True,results=results,per_cell=per_cell,
      model_refit=False,threshold_recalibrated=False,historical_csv_modified=False,
      independent_validation=False,scientific_acceptance=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reference",type=Path,required=True)
    p.add_argument("--cs35",type=Path,required=True)
    p.add_argument("--cs38",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    report=run(a.reference,{"CS2-35":a.cs35,"CS2-38":a.cs38})
    with a.output.open("x") as f:json.dump(report,f,indent=2,allow_nan=False)
    print(json.dumps(report,indent=2,allow_nan=False),flush=True)
