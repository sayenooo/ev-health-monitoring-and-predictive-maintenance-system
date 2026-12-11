"""Auxiliary McMaster measured pack-temperature forecasting; no OEM or fault claims."""
import hashlib,io,json,zipfile
from pathlib import Path
import numpy as np
from scipy.io import loadmat
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from audit_mcmaster_thermal_signals import ARCHIVE_SHA, PIN, PINS, ROOT, DOI, fetch, require

HISTORY=60
HORIZON=120
STRIDE=10
FAMILIES=("Fanoffon","HWCUST","HWFET","LA92","UDDS","US06")

def features(t):
    # Use measured channel maxima, means, and 90th percentiles only.
    s=np.column_stack((t.max(axis=1),t.mean(axis=1),np.quantile(t,.9,axis=1)))
    f=np.concatenate((s[-1],s[-1]-s[0],s.mean(axis=0),s.std(axis=0)))
    return f

def windows(t, temp):
    result=[]
    for i in range(HISTORY,len(t)-HORIZON,STRIDE):
        if not np.all(np.diff(t[i-HISTORY:i+HORIZON+1])==1):
            continue
        past=temp[i-HISTORY:i+1]
        future=temp[i+1:i+HORIZON+1]
        f=features(past)
        current=float(past[-1].max())
        trend=current+HORIZON/HISTORY*(current-float(past[0].max()))
        result.append((i,f,current,trend,float(future[-1].max()),float(future.max())))
    return result

def check():
    t=np.arange(400)
    a=np.repeat((20+t[:,None]*.01),72,axis=1)
    w=windows(t,a)
    require(len(w)>0,"synthetic windows")
    i,f,*_=w[0]
    b=a.copy();b[i+1:]+=100
    require(np.array_equal(f,windows(t,b)[0][1]),"future changed features")
    g=t.copy();g[100:]+=180
    require(all(not (i-HISTORY<100<=i+HORIZON) for i,*_ in windows(g,a)),"gap crossed")

def metric(y,p):
    e=np.asarray(p)-np.asarray(y)
    return {"mae_c":float(np.abs(e).mean()),"rmse_c":float(np.sqrt(np.mean(e**2)))}

def crossing(y,p,current,threshold):
    risk=current<threshold
    actual=y[risk]>=threshold
    pred=p[risk]>=threshold
    tp=int((actual&pred).sum()); fp=int((~actual&pred).sum())
    fn=int((actual&~pred).sum()); tn=int((~actual&~pred).sum())
    return {"at_risk":int(risk.sum()),"positive":tp+fn,"tp":tp,"fp":fp,"fn":fn,"tn":tn,
        "recall":tp/(tp+fn) if tp+fn else None,"fpr":fp/(fp+tn) if fp+tn else None}

def main():
    check()
    receipt=json.loads(Path("reports/p07_mcmaster_thermal_signals_20261212.json").read_text())
    expected={r["member"]:r for r in receipt["members"]}
    _,size,md5=PINS[PIN]
    data=fetch(ROOT+"access/datafile/"+str(PIN)+"?format=original",size)
    require(len(data)==size and hashlib.md5(data).hexdigest()==md5 and hashlib.sha256(data).hexdigest()==ARCHIVE_SHA,"archive pin")
    records={}
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        require(z.testzip() is None,"CRC")
        members=[x for x in z.namelist() if not x.endswith("/")]
        require(set(members)==set(expected),"member parity")
        for name in members:
            payload=z.read(name)
            require(hashlib.sha256(payload).hexdigest()==expected[name]["sha256"],"member pin")
            a=loadmat(io.BytesIO(payload),variable_names=["Temptime","CellTemp_R"],verify_compressed_data_integrity=True)
            t=a["Temptime"].reshape(-1);temp=a["CellTemp_R"]
            require(temp.shape==(len(t),72) and np.isfinite(temp).all() and np.isfinite(t).all() and np.all(np.diff(t)>0),"schema")
            family=name.rsplit("/",1)[-1].split("_")[0]
            require(family in FAMILIES,"unknown family")
            w=windows(t,temp)
            require(len(w)>0,"empty run")
            records[name]={"family":family,"windows":w,"maxima":temp.max(axis=1),
                "sample_count":len(t),"gap_count":int((np.diff(t)!=1).sum()),
                "candidate_origins":len(range(HISTORY,len(t)-HORIZON,STRIDE))}
    require(set(x["family"] for x in records.values())==set(FAMILIES),"family parity")
    folds=[]
    for family in FAMILIES:
        train=[x for x in records.values() if x["family"]!=family]
        test={n:x for n,x in records.items() if x["family"]==family}
        w=[row for x in train for row in x["windows"]]
        X=np.stack([r[1] for r in w]); current=np.array([r[2] for r in w])
        # Training-only reference; not a physical safety threshold.
        reference=float(np.quantile(np.concatenate([x["maxima"] for x in train]),.95))
        models={}
        for k,col in (("endpoint",4),("peak",5)):
            y=np.array([r[col] for r in w])-current
            models[k]=make_pipeline(StandardScaler(),Ridge(alpha=10.0)).fit(X,y)
        results=[]
        for name,x in test.items():
            rows=x["windows"]; xx=np.stack([r[1] for r in rows]); cur=np.array([r[2] for r in rows])
            trend=np.array([r[3] for r in rows])
            outcome={}
            for k,col in (("endpoint",4),("peak",5)):
                y=np.array([r[col] for r in rows])
                preds={"persistence":cur,"linear_trend":trend if k=="endpoint" else np.maximum(cur,trend),
                       "ridge_delta":cur+models[k].predict(xx)}
                if k=="peak":preds["ridge_delta"]=np.maximum(cur,preds["ridge_delta"])
                outcome[k]={n:metric(y,p) for n,p in preds.items()}
                if k=="peak":
                    outcome["reference_crossing"]={n:crossing(y,p,cur,reference) for n,p in preds.items()}
            results.append({"run":name,"origins":len(rows),"candidate_origins":x["candidate_origins"],
                            "gap_excluded_origins":x["candidate_origins"]-len(rows),"gap_count":x["gap_count"],"metrics":outcome})
        folds.append({"test_family":family,"train_families":[f for f in FAMILIES if f!=family],"train_origins":len(w),
                      "training_only_reference_c":reference,"runs":results})
    all_runs=[r for f in folds for r in f["runs"]]
    require(len(all_runs)==14 and len({r["run"] for r in all_runs})==14,"test coverage")
    summary={k:{m:float(np.mean([r["metrics"][k][m]["mae_c"] for r in all_runs]))
                for m in ("persistence","linear_trend","ridge_delta")} for k in ("endpoint","peak")}
    out={"doi":DOI,"archive_sha256":ARCHIVE_SHA,"scope":"same-pack auxiliary drive-family holdout",
         "history_s":HISTORY,"horizon_s":HORIZON,"origin_stride_s":STRIDE,"folds":folds,
         "equal_run_mean_mae_c":summary,"total_test_origins":sum(r["origins"] for r in all_runs),
         "gap_excluded_origins":sum(r["gap_excluded_origins"] for r in all_runs),
         "synthetic_guards_passed":True,"oem_threshold_verified":False,"physical_fault_onset_verified":False,
         "independent_physical_units_verified":False,"model_promoted":False,"original_thermal_target_validated":False}
    print(json.dumps(out,sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":
    main()
