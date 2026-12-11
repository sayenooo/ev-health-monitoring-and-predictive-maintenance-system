"""Exploratory observed-grid crossing; NOT an OEM overheating threshold or safety model."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import average_precision_score, roc_auc_score, brier_score_loss, confusion_matrix

ROOT=Path(__file__).resolve().parents[1]
COMP=ROOT/"components/thermal"
VEH=("CUP2","CUP3","CUP4","CUP5")
HORIZON=120
FEATURES=["temp","slope","stator","speed","ambient","aux","air_delta","motor_delta"]
def labels(grid, threshold, horizon=HORIZON):
    """Only complete consecutive future spans have evaluable sampled outcomes."""
    if horizon<=0 or horizon%10:raise ValueError("invalid horizon")
    d=grid.sort_values(["asset_id","session_id","time"]).copy()
    if d.duplicated(["asset_id","session_id","time"]).any():raise ValueError("duplicate grid time")
    g=d.groupby(["asset_id","session_id"],sort=False)
    full=np.ones(len(d),dtype=bool);cross=np.zeros(len(d),dtype=bool)
    for k in range(1,horizon//10+1):
        f=g.temp.shift(-k);t=g.time.shift(-k)
        full &= (f.notna() & np.isfinite(f) & ((t-d.time).dt.total_seconds()==k*10)).to_numpy()
        cross |= f.ge(threshold).to_numpy()
    available=np.isfinite(d[FEATURES].to_numpy(float)).all(axis=1)
    risk=available & d.temp.lt(threshold).to_numpy()
    d["eligible_origin"]=risk
    d["target_evaluable"]=risk & full
    d["crossed"]=pd.array(np.where(risk&full,cross.astype(float),np.nan),dtype="Float64")
    return d

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def metrics(y,p):
    y=np.asarray(y,int);p=np.asarray(p,float)
    both=len(np.unique(y))==2
    return dict(n=len(y),positives=int(y.sum()),brier=float(brier_score_loss(y,p)),
                average_precision=float(average_precision_score(y,p)) if both else None,
                roc_auc=float(roc_auc_score(y,p)) if both else None)
def alert_cut(y,p):
    # Calibration-only alert threshold; at most 10% of eligible origins.
    best=(-1.,float("inf"))
    for t in np.r_[np.unique(np.quantile(p,np.linspace(0,1,101))),np.nextafter(p.max(),np.inf)]:
        a=p>=t
        if a.mean()>.10:continue
        tp=int((a&(y==1)).sum());fp=int((a&(y==0)).sum());fn=int((~a&(y==1)).sum())
        f=2*tp/max(1,2*tp+fp+fn)
        if (f,t)>best:best=(f,float(t))
    return best[1]
def run(output):
    frozen=json.loads((COMP/"reference/runtime_sources.json").read_text())
    with tempfile.TemporaryDirectory(prefix="thermal-crossing-") as tmp:
        w=Path(tmp)
        for d in ("scripts","data"):shutil.copytree(COMP/d,w/d)
        shutil.copy2(COMP/"protocol.json",w/"protocol.json")
        for rel in ("protocol.json","data/source_manifest.json"):
            if sha(w/rel)!=frozen["files_sha256"][rel]:raise ValueError("frozen input mismatch")
        (w/"results").mkdir();(w/"data/processed").mkdir(exist_ok=True)
        sys.path.insert(0,str(w/"scripts"))
        import fetch_sources
        import run_thermal as original
        fetch_sources.main()
        grid=original.build_data()
        if sha(w/"data/processed/thermal_grid_10s.parquet")!=frozen["files_sha256"]["data/processed/thermal_grid_10s.parquet"]:raise ValueError("frozen grid hash mismatch")
        base=original.base_features(grid)
        folds=[]
        for i,test in enumerate(VEH):
            cal=VEH[(i+1)%len(VEH)];fit=[v for v in VEH if v not in (test,cal)]
            # Fixed training-only 95th percentile of observed inlet temperatures.
            threshold=float(grid.loc[grid.asset_id.isin(fit),"temp"].dropna().quantile(.95))
            d=labels(base,threshold)
            roles={"fit":d.asset_id.isin(fit),"calibration":d.asset_id.eq(cal),"test":d.asset_id.eq(test)}
            parts={k:d.loc[m&d.target_evaluable].copy() for k,m in roles.items()}
            counts={k:dict(at_risk_origins=int((m&d.eligible_origin).sum()),evaluable=len(parts[k]),positive=int(parts[k].crossed.sum()),unknown_future=int((m&d.eligible_origin&~d.target_evaluable).sum())) for k,m in roles.items()}
            tr,ca,te=[parts[k] for k in ("fit","calibration","test")]
            f=dict(test_vehicle=test,fit_vehicles=fit,calibration_vehicle=cal,reference_level_c=threshold,counts=counts,models={})
            if min(len(tr),len(ca),len(te))==0 or tr.crossed.nunique()!=2:
                f["status"]="insufficient_fit_or_evaluation";folds.append(f);continue
            ytr=tr.crossed.to_numpy(int);yca=ca.crossed.to_numpy(int);yte=te.crossed.to_numpy(int)
            features={"temperature_slope_logistic":["temp","slope"],"full_context_logistic":FEATURES}
            predictions={"fit_prevalence":(np.full(len(ca),ytr.mean()),np.full(len(te),ytr.mean())),
                         "linear_crossing_heuristic":((ca.temp+HORIZON*ca.slope>=threshold).to_numpy(float),(te.temp+HORIZON*te.slope>=threshold).to_numpy(float))}
            for name,cols in features.items():
                m=make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=1000,random_state=2026))
                m.fit(tr[cols],ytr);predictions[name]=(m.predict_proba(ca[cols])[:,1],m.predict_proba(te[cols])[:,1])
            for name,(pc,pt) in predictions.items():
                t=alert_cut(yca,pc);alert=pt>=t
                tn,fp,fn,tp=confusion_matrix(yte,alert,labels=[0,1]).ravel()
                f["models"][name]=dict(**metrics(yte,pt),calibration_alert_threshold=t,
                    calibration_alert_fraction=float((pc>=t).mean()),test_alert_fraction=float(alert.mean()),
                    tp=int(tp),fp=int(fp),fn=int(fn),tn=int(tn),recall=float(tp/(tp+fn)) if tp+fn else None,
                    fpr=float(fp/(fp+tn)) if fp+tn else None)
            f["status"]="evaluated";folds.append(f)
            print(test,"reference level",threshold,"test counts",counts["test"],flush=True)
        z=dict(status="THERMAL_EXPLORATORY_REFERENCE_CROSSING",horizon_seconds=HORIZON,
          threshold_policy="fit vehicles only empirical 95th percentile; not OEM limit",
          grid_hash=frozen["files_sha256"]["data/processed/thermal_grid_10s.parquet"],
          outcome="any sampled temperature >= reference in next 120s; origin below reference; complete future spans only",
          folds=folds,physical_oem_threshold_verified=False,field_fault_validation=False,
          original_models_replaced=False,scientific_acceptance=False,raw_records_published=False)
        with output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
        print(json.dumps(z,indent=2,allow_nan=False),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
