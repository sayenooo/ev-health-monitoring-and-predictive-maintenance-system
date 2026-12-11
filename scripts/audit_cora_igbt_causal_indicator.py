"""CORA IGBT: source-pinned exploratory causal 60 s indicator baseline audit."""
import argparse
import json
from pathlib import Path
import tempfile
import numpy as np
from scipy.io import loadmat
from audit_cora_igbt_source import FILES, fetch
from audit_cora_igbt_signals import SHA, vector

WIDTH = 60.0
CURRENT_MIN = 20.0
MIN_SAMPLES = 50

def aggregate(t, i, v, end):
    if not (len(t)==len(i)==len(v) and len(t)>1 and np.isfinite(t).all()
            and np.isfinite(i).all() and np.isfinite(v).all() and np.all(np.diff(t)>0)):
        raise ValueError("invalid aligned source vectors")
    if t[0] != 0 or end > t[-1]:
        raise ValueError("invalid observed interval")
    n = int(end//WIDTH)
    out = np.full(n, np.nan)
    counts = np.zeros(n, dtype=np.int64)
    edges = np.searchsorted(t, np.arange(n+1)*WIDTH, side="left")
    for k in range(n):
        a,b = edges[k:k+2]
        selected = v[a:b][i[a:b]>=CURRENT_MIN]
        counts[k] = len(selected)
        if len(selected)>=MIN_SAMPLES:
            out[k] = np.median(selected)
    return out, counts

def evaluate(z):
    # Each origin is end of bin k. Feature history is bins k-1,k only.
    # Both baselines use exactly the same eligible targets at end of bin k+1.
    eligible = np.flatnonzero(np.isfinite(z[:-2]) & np.isfinite(z[1:-1]) & np.isfinite(z[2:])) + 1
    if not len(eligible):
        return {"eligible_origins":0,"potential_origins":max(0,len(z)-2),"status":"NO_ELIGIBLE_ORIGINS"}
    actual = z[eligible+1]
    predictions = {"persistence":z[eligible],"past_two_bin_trend":2*z[eligible]-z[eligible-1]}
    out = {}
    for k,p in predictions.items():
        err = actual-p
        out[k] = {"mae":float(np.mean(np.abs(err))),"rmse":float(np.sqrt(np.mean(err**2)))}
    return {"eligible_origins":len(eligible),"potential_origins":len(z)-2,"metrics":out,
            "relative_trend_mae_improvement":(1-out["past_two_bin_trend"]["mae"]/out["persistence"]["mae"]) if out["persistence"]["mae"]>0 else None}

def selftest():
    t=np.arange(0,241,dtype=float); i=np.full(len(t),25.0); v=t.copy()
    z,c=aggregate(t,i,v,240)
    assert np.array_equal(z,[29.5,89.5,149.5,209.5])
    assert np.array_equal(c,[60]*4)
    assert evaluate(z)["metrics"]["past_two_bin_trend"]["mae"]==0
    assert np.array_equal(aggregate(t[:121],i[:121],v[:121],120)[0],z[:2])
    i[60:120]=0
    z,_=aggregate(t,i,v,240)
    assert np.isnan(z[1]) and evaluate(z)["eligible_origins"]==0

def main(device):
    selftest()
    with tempfile.TemporaryDirectory(prefix="cora-igbt-indicator-") as tmp:
        p=Path(tmp)/(device+".mat")
        pin=fetch(p,FILES[p.name])
        if pin["sha256"]!=SHA[device]:
            raise ValueError("historical SHA mismatch")
        raw=loadmat(p,simplify_cells=True,variable_names=[device],verify_compressed_data_integrity=True)[device]["Electric"]
        t,i,v=(vector(raw[k]).astype(np.float64,copy=False) for k in ("E_time","Ic","Vce"))
        z,counts=aggregate(t,i,v,float(t[-1]))
        cutoff=(len(z)//2)*WIDTH
        j=np.searchsorted(t,cutoff,side="right")
        # Include first sample at/after cutoff only for coverage, never in bins.
        if j<len(t) and t[j-1]<cutoff:
            j+=1
        prefix,_=aggregate(t[:j],i[:j],v[:j],cutoff)
        if not np.array_equal(prefix,z[:len(prefix)],equal_nan=True):
            raise ValueError("prefix mismatch")
        result={"device":device,"source":pin,"modified_device":device=="DUT2",
                "sample_instants":len(t),"duration_s":float(t[-1]),"complete_bins":len(z),
                "eligible_bins":int(np.isfinite(z).sum()),"conditioned_samples":int(counts.sum()),
                "conditioned_count_min":int(counts.min()),"conditioned_count_max":int(counts.max()),
                "prefix_invariance":True,"evaluation":evaluate(z),
                "scope":"source-recorded Vce median at Ic>=20, complete 60s bins; not gate-qualified on-state",
                "model_trained":False,"whole_ev_inverter_validation":False,"endpoint_verified":False,
                "scientific_acceptance":False,"raw_records_published":False}
    print(json.dumps(result,sort_keys=True,allow_nan=False),flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--device",choices=sorted(SHA),required=True)
    main(p.parse_args().device)
