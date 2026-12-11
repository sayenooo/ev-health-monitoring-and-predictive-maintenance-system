"""Exploratory held-out-DUT forecast of the fixed CORA current-conditioned Vce indicator."""
import json
from pathlib import Path
import tempfile
import numpy as np
from scipy.io import loadmat
from audit_cora_igbt_source import FILES, fetch
from audit_cora_igbt_signals import SHA, vector
from audit_cora_igbt_causal_indicator import aggregate, evaluate, selftest

ALPHA = 0.01
DEVICES = ("DUT1","DUT2","DUT3")
EXPECTED = {"DUT1":2995,"DUT2":2486,"DUT3":2085}

def examples(z):
    k = np.flatnonzero(np.isfinite(z[:-2]) & np.isfinite(z[1:-1]) & np.isfinite(z[2:]))+1
    x = np.column_stack((z[k], z[k]-z[k-1]))
    return x, z[k+1]-z[k], k

def fit(parts):
    # Equal training-device total weights; all scaler/fit statistics from train only.
    x = np.concatenate([a for a,y,k in parts])
    y = np.concatenate([y for a,y,k in parts])
    w = np.concatenate([np.full(len(a),1/(len(parts)*len(a))) for a,y,k in parts])
    mu = w @ x
    sd = np.sqrt(w @ ((x-mu)**2))
    sd[sd==0] = 1
    a = np.column_stack((np.ones(len(x)),(x-mu)/sd))
    beta = np.linalg.solve(a.T@(w[:,None]*a)+np.diag([0,ALPHA,ALPHA]),a.T@(w*y))
    return mu,sd,beta

def predict(x, model):
    mu,sd,beta=model
    return x[:,0]+np.column_stack((np.ones(len(x)),(x-mu)/sd))@beta

def metrics(y,p):
    e=y-p
    return {"mae_v":float(np.mean(np.abs(e))),"rmse_v":float(np.sqrt(np.mean(e**2)))}

def selfcheck():
    selftest()
    z=np.arange(8,dtype=float)
    x,y,k=examples(z)
    assert np.array_equal(k,np.arange(1,7))
    assert np.array_equal(y,np.ones(6))
    m=fit([(x,y,k),(x+1,y,k)])
    assert np.allclose(predict(x,m),x[:,0]+1)
    assert np.array_equal(examples(z[:5])[0],x[:3])

def main():
    selfcheck()
    parts, pins, prefix = {}, {}, {}
    with tempfile.TemporaryDirectory(prefix="cora-heldout-") as tmp:
        for dev in DEVICES:
            p=Path(tmp)/(dev+".mat")
            pin=fetch(p,FILES[p.name])
            if pin["sha256"]!=SHA[dev]:raise ValueError("source pin mismatch")
            raw=loadmat(p,simplify_cells=True,variable_names=[dev],verify_compressed_data_integrity=True)[dev]["Electric"]
            t,i,v=(vector(raw[k]).astype(np.float64,copy=False) for k in ("E_time","Ic","Vce"))
            z,_=aggregate(t,i,v,float(t[-1]))
            x,y,k=examples(z)
            assert len(k)==EXPECTED[dev]
            cut=len(z)//2
            # Perturb future bins, require all feature vectors before cut unchanged.
            zz=z.copy();zz[cut:]+=123
            xx,_,kk=examples(zz)
            assert np.array_equal(kk,k) and np.array_equal(xx[kk<cut],x[k<cut])
            parts[dev]=(x,y,k);pins[dev]=pin
            prefix[dev]={"cut_bin":cut,"feature_invariance":True}
            del raw,t,i,v,z,zz,xx
            p.unlink()
    folds=[]
    for dev in DEVICES:
        train=[d for d in DEVICES if d!=dev]
        m=fit([parts[d] for d in train])
        x,y,k=parts[dev]
        actual=x[:,0]+y
        predictions={"persistence":x[:,0],"two_bin_trend":x[:,0]+x[:,1],
                     "quarter_trend":x[:,0]+0.25*x[:,1],"ridge_delta":predict(x,m)}
        ms={name:metrics(actual,p) for name,p in predictions.items()}
        base=ms["persistence"]["mae_v"]
        for v in ms.values():v["relative_mae_improvement_vs_persistence"]=1-v["mae_v"]/base if base>0 else None
        folds.append({"test_device":dev,"modified_test_device":dev=="DUT2","train_devices":train,
            "train_counts":{d:len(parts[d][0]) for d in train},"test_origins":len(k),"metrics":ms,
            "train_only_scaler_mean":m[0].tolist(),"train_only_scaler_sd":m[1].tolist(),
            "ridge_coefficients":m[2].tolist(),"prefix_feature_check":prefix[dev]})
    names=folds[0]["metrics"]
    means={n:float(np.mean([f["metrics"][n]["mae_v"] for f in folds])) for n in names}
    print(json.dumps({"scope":"exploratory held-out laboratory DUT, fixed current-conditioned indicator",
        "source_pins":pins,"folds":folds,"total_test_origins":sum(f["test_origins"] for f in folds),
        "equal_device_mean_mae_v":means,"ridge_relative_mae_improvement":1-means["ridge_delta"]/means["persistence"],
        "model_trained":True,"model_promoted":False,"independent_physical_identity_adjudicated":False,
        "gate_qualified_equivalence":False,"whole_ev_inverter_validation":False,"scientific_acceptance":False,
        "raw_records_published":False},sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":main()
