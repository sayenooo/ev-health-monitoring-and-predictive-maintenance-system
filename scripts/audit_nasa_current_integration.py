"""Independent coulomb-counting audit; no target fitting or data replacement."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import numpy as np
from scipy.io import loadmat
from audit_nasa_primary_capacity import CELLS, mat_files

PINS = {
 "B0005":"0eae4585baf3f200c09fe24c5ab884f1889679fc75206ca1aa19da704104f0b0",
 "B0006":"fa818ab4db5db8ab21e910b6dd6c3e20d3761bb9672089e1a4de8f96074616c5",
 "B0007":"d022afa086efaf54ab5b63f05220f5be178c8027e2fa8d68589db0e85a441a3b",
 "B0018":"d1e6c923a43ea1c9666b3a90bbb521757a067fd60b4d17dbfaa49c50b179da69",
}
def vector(x):
    a=np.asarray(x,dtype=float)
    if a.ndim!=1 or len(a)<2 or not np.isfinite(a).all():
        raise ValueError("invalid measurement vector")
    return a

def integrate(t,i,v):
    t,i,v=map(vector,(t,i,v))
    if not len(t)==len(i)==len(v):
        raise ValueError("inconsistent vector lengths")
    dt=np.diff(t)
    if (dt<0).any():
        raise ValueError("time reversals")
    # Current_measured is signed; discharge convention is negative.
    areas=-(i[:-1]+i[1:])*dt/7200
    full=float(areas.sum())
    cross=np.flatnonzero(v<=2.7)
    cutoff=None
    if len(cross):
        k=int(cross[0])
        if k==0:
            cutoff=0.
        else:
            f=float((v[k-1]-2.7)/(v[k-1]-v[k]))
            ic=i[k-1]+f*(i[k]-i[k-1])
            cutoff=float(areas[:k-1].sum()-(i[k-1]+ic)*dt[k-1]*f/7200)
    # External CellTwin hypothesis: include the first loaded observed sample below 2.7 V.
    loaded=np.flatnonzero((v<2.7)&(i<0))
    discrete=float(areas[:int(loaded[0])].sum()) if len(loaded) else None
    # Reproduce the documented third-party convention: discharge-only throughput,
    # 1 mA rest threshold, first strictly sub-2.7 V loaded sample included.
    discharge=np.maximum(-i,0.)
    loaded_exact=np.flatnonzero((v<2.7)&(discharge>0.001))
    end=int(loaded_exact[0]) if len(loaded_exact) else len(t)-1
    throughput=float(((discharge[:end]+discharge[1:end+1])*dt[:end]/7200).sum())
    return dict(celltwin_style_ah=throughput,celltwin_cutoff_reached=bool(len(loaded_exact)),first_loaded_below_2p7v_net_ah=discrete,samples=len(t),first_time_s=float(t[0]),duration_s=float(t[-1]-t[0]),
        duplicate_time_steps=int((dt==0).sum()),max_gap_s=float(dt.max()),
        positive_current_samples=int((i>0).sum()),negative_current_samples=int((i<0).sum()),
        full_net_ah=full,first_2p7v_net_ah=cutoff,voltage_final_v=float(v[-1]))

def stats(rows,key):
    a=np.asarray([r[key]-r["published_ah"] for r in rows if r.get(key) is not None])
    if not len(a): return dict(n=0)
    published=np.asarray([r["published_ah"] for r in rows if r.get(key) is not None])
    relative=np.abs(a)/published
    return dict(n=len(a),median_abs_relative=float(np.median(relative)),max_abs_relative=float(relative.max()),within_20ppm=int((relative<=2e-5).sum()),bias_ah=float(a.mean()),mae_ah=float(np.abs(a).mean()),
        rmse_ah=float(np.sqrt(np.mean(a*a))),max_abs_ah=float(np.abs(a).max()),
        within_1mAh=int((np.abs(a)<=.001).sum()),within_10mAh=int((np.abs(a)<=.01).sum()))

def audit(path):
    allrows=[]; summaries=[]
    for cell,raw in sorted(mat_files(path).items()):
        if hashlib.sha256(raw).hexdigest()!=PINS[cell]: raise ValueError("MAT hash mismatch")
        cycles=loadmat(io.BytesIO(raw),simplify_cells=True,verify_compressed_data_integrity=True)[cell]["cycle"]
        rows=[]; idx=0
        for cycle in np.atleast_1d(cycles):
            if str(cycle["type"]).strip()!="discharge": continue
            idx+=1; d=cycle["data"]
            cap=np.asarray(d["Capacity"],dtype=float)
            if cap.size!=1 or not np.isfinite(cap).all() or cap.item()<=0:
                raise ValueError("invalid published capacity")
            row=dict(cell=cell,discharge_index=idx,published_ah=cap.item())
            try:
                row.update(integrate(d["Time"],d["Current_measured"],d["Voltage_measured"]))
                row["valid"]=True
            except (ValueError,KeyError) as e:
                row.update(valid=False,error=str(e))
            rows.append(row)
        if idx!=CELLS[cell]: raise ValueError("discharge count mismatch")
        valid=[r for r in rows if r["valid"]]
        summaries.append(dict(cell=cell,expected=idx,valid=len(valid),invalid=idx-len(valid),
            full=stats(valid,"full_net_ah"),cutoff_2p7v=stats(valid,"first_2p7v_net_ah"),
            discrete_loaded_2p7v=stats(valid,"first_loaded_below_2p7v_net_ah"),
            celltwin_style=stats(valid,"celltwin_style_ah"),celltwin_cutoff_count=sum(r["celltwin_cutoff_reached"] for r in valid),
            duplicate_time_steps=sum(r["duplicate_time_steps"] for r in valid),
            positive_current_samples=sum(r["positive_current_samples"] for r in valid)))
        allrows.extend(rows)
    valid=[r for r in allrows if r["valid"]]
    return dict(source="revision-pinned mirror MAT; third-party manifest corroborated",
        method="negative signed trapezoidal measured current, no sorting, clipping or extrapolation",
        cutoff_method="secondary diagnostic: first measured crossing of 2.7 V, linear interpolation",
        discrete_method="first sample with voltage strictly below 2.7 V and measured current negative; include the entire interval, no interpolation; hypothesis from https://pypi.org/project/celltwin/",
        external_method="discharge-only trapezoid, 1 mA rest threshold, strict sub-2.7 V loaded sample included; no cutoff uses full trace; CellTwin revision 7f8836785667541ec0128d911770781d4e7b4de1",
        thresholds="1 and 10 mAh and 20 ppm descriptive only; not instrument accuracy or acceptance criteria",
        expected=sum(CELLS.values()),valid=len(valid),invalid=len(allrows)-len(valid),
        full=stats(valid,"full_net_ah"),cutoff_2p7v=stats(valid,"first_2p7v_net_ah"),
            discrete_loaded_2p7v=stats(valid,"first_loaded_below_2p7v_net_ah"),
            celltwin_style=stats(valid,"celltwin_style_ah"),celltwin_cutoff_count=sum(r["celltwin_cutoff_reached"] for r in valid),
        cells=summaries,rows=allrows,publisher_zip_verified=False,
        historical_csv_modified=False,model_retrained=False,scientific_acceptance=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    r=audit(a.archive)
    with a.output.open("x") as f:json.dump(r,f,indent=2,allow_nan=False)
    print(json.dumps({k:v for k,v in r.items() if k!="rows"},indent=2,allow_nan=False),flush=True)
    if r["invalid"]:raise SystemExit(1)
