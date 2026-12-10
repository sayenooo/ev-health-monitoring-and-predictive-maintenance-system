"""New v0.5 laboratory-cell ridge regression, not an existing promoted EV model."""
import csv
import hashlib
import io
import math
from functools import lru_cache
from pathlib import Path
from statistics import mean, pstdev

DATA = Path(__file__).resolve().parents[1]/"components/battery/data/processed/nasa_capacity.csv"
TRAIN = ("B0005","B0006","B0007")
TEST = "B0018"
ALPHA = 1.0
CONTEXT = "nasa_lab_18650_cell"
class ModelUnavailable(RuntimeError):
    pass

def windows(cells, ids):
    rows=[]
    for id in ids:
        v=cells[id]
        for i in range(5,len(v)-5):
            rows.append((v[i],v[i]-v[i-5],v[i+5]-v[i]))
    return rows

def features(history):
    return history[-1],history[-1]-history[0]

def fit(rows):
    means=[mean(r[j] for r in rows) for j in range(2)]
    scales=[pstdev(r[j] for r in rows) or 1 for j in range(2)]
    z=[[(r[j]-means[j])/scales[j] for j in range(2)] for r in rows]
    ybar=mean(r[2] for r in rows)
    a=sum(x[0]**2 for x in z)+ALPHA
    b=sum(x[0]*x[1] for x in z)
    d=sum(x[1]**2 for x in z)+ALPHA
    u=sum(x[0]*(r[2]-ybar) for x,r in zip(z,rows))
    v=sum(x[1]*(r[2]-ybar) for x,r in zip(z,rows))
    det=a*d-b*b
    return {"mean":means,"scale":scales,"intercept":ybar,"weights":[(d*u-b*v)/det,(a*v-b*u)/det]}

def forecast(m,last,change):
    return last+m["intercept"]+sum(w*(x-a)/s for w,x,a,s in zip(m["weights"],(last,change),m["mean"],m["scale"]))

@lru_cache(maxsize=1)
def load():
    try:
        raw=DATA.read_bytes()
        cells={}
        for r in csv.DictReader(io.StringIO(raw.decode())):
            if r["measurement_context"]!="lab_18650_cell" or r["source"]!="NASA_PCoE_secondary_extraction":
                raise ValueError()
            v=float(r["capacity_ah"]);i=int(r["discharge_index"])
            series=cells.setdefault(r["battery_id"],[])
            if i!=len(series)+1 or not math.isfinite(v) or v<=0: raise ValueError()
            series.append(v)
        if set(cells)!=set((*TRAIN,TEST)) or sum(map(len,cells.values()))!=636: raise ValueError()
        train=windows(cells,TRAIN);test=windows(cells,(TEST,))
        m=fit(train)
        errors=[abs(forecast(m,l,c)-(l+y)) for l,c,y in test]
        baseline=[abs(y) for l,c,y in test]
        domain=[[min(r[j] for r in train),max(r[j] for r in train)] for j in range(2)]
        return m,{"model":"ridge_capacity_delta_v05","source":"NASA PCoE secondary extraction",
            "source_sha256":hashlib.sha256(raw).hexdigest(),"train_cells":list(TRAIN),"test_cell":TEST,
            "training_windows":len(train),"test_windows":len(test),"horizon_cycles":5,
            "ridge_alpha":ALPHA,"mae_ah":mean(errors),"persistence_mae_ah":mean(baseline),
            "training_feature_ranges":domain,"independent_ev_validation":False,
            "qualification":"One held-out laboratory cell; overlapping windows; no independent physical EV acceptance or interval guarantee."}
    except (OSError,ValueError,KeyError,TypeError,ZeroDivisionError) as e:
        raise ModelUnavailable("Training dataset unavailable") from e

def model_report():
    return load()[1]

def predict(payload):
    if not isinstance(payload,dict) or set(payload)!={"context","capacity_ah"} or payload["context"]!=CONTEXT:
        raise ValueError("Unsupported context")
    h=payload["capacity_ah"]
    if not isinstance(h,list) or len(h)!=6 or any(type(x) not in (int,float) or not math.isfinite(x) or not 0<x<=5 for x in h):
        raise ValueError("Six consecutive laboratory measurements required")
    m,report=load()
    x=features(h)
    if any(not lo<=v<=hi for v,(lo,hi) in zip(x,report["training_feature_ranges"])):
        return {"status":"unavailable","reason":"outside_training_feature_range","estimate_ah":None,
                "horizon_cycles":5,"field_validated":False,"trained_model_inference":False}
    y=forecast(m,*x)
    if not math.isfinite(y) or y<=0:
        return {"status":"unavailable","reason":"invalid_model_output","estimate_ah":None,
                "horizon_cycles":5,"field_validated":False,"trained_model_inference":False}
    return {"status":"available","estimate_ah":y,"persistence_ah":h[-1],"horizon_cycles":5,
            "model":report["model"],"source_sha256":report["source_sha256"],"field_validated":False,
            "trained_model_inference":True,"confidence_interval":None}
