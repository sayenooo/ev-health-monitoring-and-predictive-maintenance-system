"""Reproduce the original Iteration 15 B0005-held-out Ridge folds without sklearn runtime.
Only horizons 5 and 10, fitting cells B0007/B0018, calibration B0006, heldout B0005.
No target from B0005 is used in fitting or issuance. Not arbitrary EV inference.
"""
import csv, math, hashlib
from pathlib import Path
from functools import lru_cache
from statistics import mean, pstdev, stdev

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"components/battery/data/processed/nasa_capacity.csv"
ARCHIVE=ROOT/"results/iteration15/REAL_NASA_UNSEEN_CELL/heldout_cell_predictions.csv"
FIT=("B0007","B0018")
CAL="B0006"
TEST="B0005"
HORIZONS=(5,10)
ALPHA=10.0

class OriginalUnavailable(RuntimeError): pass

def features(s, i):
    return [s[i],s[i-1],s[i-3],s[i]-s[i-1],(s[i]-s[i-5])/5,stdev(s[i-5:i+1]),float(i+1)]

def solve(a,b):
    m=[list(row)+[v] for row,v in zip(a,b)]
    n=len(m)
    for i in range(n):
        pivot=max(range(i,n),key=lambda j:abs(m[j][i]))
        m[i],m[pivot]=m[pivot],m[i]
        z=m[i][i]
        if abs(z)<1e-12: raise ValueError("Singular fit")
        m[i]=[v/z for v in m[i]]
        for j in range(n):
            if j!=i:
                z=m[j][i]
                m[j]=[v-z*w for v,w in zip(m[j],m[i])]
    return [row[-1] for row in m]

def fit_model(rows):
    x=[a for a,b in rows];y=[b for a,b in rows]
    mu=[mean(row[j] for row in x) for j in range(7)]
    scale=[pstdev(row[j] for row in x) or 1 for j in range(7)]
    z=[[(v-m)/s for v,m,s in zip(row,mu,scale)] for row in x]
    ym=mean(y)
    a=[[sum(row[i]*row[j] for row in z)+(ALPHA if i==j else 0) for j in range(7)] for i in range(7)]
    b=[sum(row[i]*(v-ym) for row,v in zip(z,y)) for i in range(7)]
    w=solve(a,b)
    return lambda row:ym+sum(c*(v-m)/s for c,v,m,s in zip(w,row,mu,scale))

@lru_cache(maxsize=1)
def load():
    try:
        raw=DATA.read_bytes()
        cells={}
        for r in csv.DictReader(raw.decode().splitlines()):
            if r["source"]!="NASA_PCoE_secondary_extraction" or r["measurement_context"]!="lab_18650_cell":raise ValueError("Source")
            a=cells.setdefault(r["battery_id"],[])
            v=float(r["capacity_ah"])
            if int(r["discharge_index"])!=len(a)+1 or not math.isfinite(v) or v<=0:raise ValueError("Row")
            a.append(v)
        if set(cells)!=set((*FIT,CAL,TEST)) or sum(map(len,cells.values()))!=636:raise ValueError("Inventory")
        s={k:[x/v[0] for x in v] for k,v in cells.items()}
        models={}
        archived=list(csv.DictReader(ARCHIVE.read_text().splitlines()))
        for h in HORIZONS:
            def rows(k):
                a=s[k]
                return [(features(a,i),a[i+h]) for i in range(5,len(a)-h)]
            train=[row for k in FIT for row in rows(k)]
            model=fit_model(train)
            residuals=sorted(abs(model(x)-y) for x,y in rows(CAL))
            rank=math.ceil((len(residuals)+1)*.9)
            q=residuals[rank-1]
            test=rows(TEST)
            expected=[r for r in archived if int(r["horizon"])==h and r["heldout_cell"]==TEST]
            if len(expected)!=len(test) or not expected:raise ValueError("Parity inventory")
            errors=[]
            for i,(x,y) in enumerate(test,6):
                a=expected[i-6]
                if int(a["origin_cycle"])!=i or int(a["target_cycle"])!=i+h or a["selected_model"]!="ridge":raise ValueError("Parity identity")
                p=100*model(x)
                if abs(p-float(a["selected_pred_soh_pct"]))>1e-7 or abs(p-100*q-float(a["model_lower_pct"]))>1e-7 or abs(p+100*q-float(a["model_upper_pct"]))>1e-7:raise ValueError("Parity mismatch")
                errors.append(abs(p-100*y))
            models[h]=(model,q,{"horizon_cycles":h,"fit_windows":len(train),"calibration_windows":len(residuals),"test_windows":len(test),"mae_pp":mean(errors),"persistence_mae_pp":mean(abs(100*(x[0]-y)) for x,y in test),"empirical_coverage":mean(abs(model(x)-y)<=q+1e-12 for x,y in test),"radius_pp":100*q,"archive_parity":True,"max_origin":len(s[TEST])-h})
        return s,models,hashlib.sha256(raw).hexdigest(),hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()
    except (OSError,ValueError,KeyError,IndexError,TypeError,ZeroDivisionError) as e:raise OriginalUnavailable("Original fold unavailable or parity failed") from e

def metadata():
    s,models,data_hash,archive_hash=load()
    return {"study":"Iteration 15 original selected Ridge folds","fit_cells":list(FIT),"calibration_cell":CAL,"heldout_cell":TEST,"folds":[models[h][2] for h in HORIZONS],"source_sha256":data_hash,"reference_archive_sha256":archive_hash,"field_validated":False,"scope":"Historical held-out laboratory cell only; empirical interval, no coverage guarantee"}

def issue(payload):
    if not isinstance(payload,dict) or set(payload)!={"horizon_cycles","origin_cycle"}:raise ValueError("Invalid input")
    h,i=payload["horizon_cycles"],payload["origin_cycle"]
    if type(h) is not int or h not in HORIZONS or type(i) is not int:raise ValueError("Invalid selection")
    s,models,data_hash,_=load()
    model,q,m=models[h]
    if not 6<=i<=m["max_origin"]:raise ValueError("Origin outside historical evaluation")
    # Only observed history through origin enters this calculation.
    x=features(s[TEST][:i],i-1)
    y=100*model(x)
    return {"heldout_cell":TEST,"origin_cycle":i,"target_cycle":i+h,"observed_soh_pct":100*x[0],"forecast_soh_pct":y,"persistence_soh_pct":100*x[0],"lower_pct":y-100*q,"upper_pct":y+100*q,"trained_model_inference":True,"field_validated":False,"archive_parity_verified":True,"source_sha256":data_hash,"qualification":"Historical rolling-origin recomputation, not live EV inference. No target label returned; empirical interval has no formal coverage guarantee."}
