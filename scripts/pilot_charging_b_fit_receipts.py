"""Charging B prospective temporal fit/calibration receipt.
Same previously exposed network; no test scoring, model promotion, or new selection.
"""
import argparse,hashlib,json,shutil,subprocess,sys,tempfile
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OrdinalEncoder
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss
from threadpoolctl import threadpool_limits
from healthcar.fit_receipts import digest,require,hash_json

ROOT=Path(__file__).resolve().parents[1]
COMP=ROOT/"components/charging"

def nh(x):return hashlib.sha256(np.ascontiguousarray(x,dtype="<f8").tobytes()).hexdigest()

def mixed_manifest(d,num,cat):
    require(len(d)>0 and not d.row_id.duplicated().any(),"empty or duplicate role")
    x=d[num+cat].copy();y=d.target30.to_numpy(dtype=np.int64,copy=True)
    require(not x.isna().any().any() and np.isfinite(x[num].to_numpy(float)).all(),"invalid input")
    require(set(np.unique(y))<={0,1},"invalid label")
    require(all(x[c].map(lambda v:isinstance(v,str)).all() for c in cat),"invalid categorical type")
    record=dict(rows=len(d),row_ids_sha256=hashlib.sha256(np.ascontiguousarray(d.row_id.to_numpy(),dtype="<i8").tobytes()).hexdigest(),
        numeric_features_sha256=nh(x[num].to_numpy()),categorical_features_sha256=hash_json(x[cat].values.tolist()),
        target_sha256=hashlib.sha256(np.ascontiguousarray(y,dtype="<i8").tobytes()).hexdigest(),
        numeric_columns=num,categorical_columns=cat,feature_dtypes={c:str(x[c].dtype) for c in x},
        start_min=str(d.start.min()),start_max=str(d.start.max()),label_available_max=str(d.label_available.max()))
    return record,x,y

def logit(p):
    p=np.clip(np.asarray(p),1e-6,1-1e-6)
    return np.log(p/(1-p)).reshape(-1,1)

def calfit(p,y,ids):
    x=logit(p);target=np.asarray(y,dtype=np.int64)
    r=dict(rows=len(x),row_ids_sha256=hashlib.sha256(np.ascontiguousarray(ids,dtype="<i8").tobytes()).hexdigest(),
           logit_sha256=nh(x),target_sha256=hashlib.sha256(np.ascontiguousarray(target,dtype="<i8").tobytes()).hexdigest())
    m=LogisticRegression(C=1.,max_iter=400).fit(x,target)
    require(nh(x)==r["logit_sha256"],"calibrator changed input")
    return m,r

def main(out):
    pins=json.loads((COMP/"reference/runtime_sources.json").read_text())["files_sha256"]
    with tempfile.TemporaryDirectory(prefix="charging-b-fit-") as tmp:
        w=Path(tmp)
        for name in ("scripts","data"):shutil.copytree(COMP/name,w/name)
        shutil.copy2(COMP/"session_risk_protocol.json",w/"session_risk_protocol.json")
        for rel in ("session_risk_protocol.json","data/transactions_source/source_manifest.json"):require(digest(w/rel)==pins[rel],"protocol pin")
        for script in ("fetch_session_sources.py","prepare_session_risk.py"):
            subprocess.run([sys.executable,str(w/"scripts"/script)],check=True)
        source=w/"results/session_risk/session_features.parquet"
        require(digest(source)==pins["results/session_risk/session_features.parquet"],"prepared table pin")
        d=pd.read_parquet(source);cfg=json.loads((w/"session_risk_protocol.json").read_text())
        num=cfg["numeric_features"];cat=cfg["categorical_features"]
        require(len(d)==441072 and not d.row_id.duplicated().any(),"source inventory")
        require((d.history_max_end_ns.lt(d.start.astype("int64"))|d.history_max_end_ns.eq(-1)).all(),"future history")
        names=("train","selection","calibration","test")
        parts={k:d[d.role==k].copy() for k in names}
        require([len(parts[k]) for k in names]==[185874,41787,57535,155841],"historical role inventory")
        for k,j in zip(names,names[1:]):
            require(parts[k].label_available.max()<parts[j].start.min(),"temporal role leakage")
        rec={};xs={};ys={}
        for k,v in parts.items():rec[k],xs[k],ys[k]=mixed_manifest(v,num,cat)
        pre=ColumnTransformer([("num","passthrough",num),("cat",OrdinalEncoder(handle_unknown="use_encoded_value",unknown_value=-1),cat)],sparse_threshold=0)
        model=make_pipeline(pre,HistGradientBoostingClassifier(max_iter=120,max_leaf_nodes=15,min_samples_leaf=100,learning_rate=.08,l2_regularization=10,early_stopping=False,random_state=2026,categorical_features=list(range(len(num),len(num+cat)))))
        with threadpool_limits(limits=2):
            model.fit(xs["train"],ys["train"])
            require(nh(xs["train"][num].to_numpy())==rec["train"]["numeric_features_sha256"] and hash_json(xs["train"][cat].values.tolist())==rec["train"]["categorical_features_sha256"] and hashlib.sha256(np.ascontiguousarray(ys["train"],dtype="<i8").tobytes()).hexdigest()==rec["train"]["target_sha256"],"fit changed input")
            vp=model.predict_proba(xs["selection"])[:,1];cp=model.predict_proba(xs["calibration"])[:,1]
        ca=parts["calibration"];y=ys["calibration"];mid=ca.start.iloc[len(ca)//2]
        first=((ca.start<mid)&(ca.label_available<mid)).to_numpy();second=ca.start.ge(mid).to_numpy()
        require(not (first&second).any() and ca.loc[first,"label_available"].max()<ca.loc[second,"start"].min(),"calibration leakage")
        early,early_r=calfit(cp[first],y[first],ca.row_id.to_numpy()[first])
        later=early.predict_proba(logit(cp[second]))[:,1]
        raw_brier=float(brier_score_loss(y[second],cp[second]));platt_brier=float(brier_score_loss(y[second],later))
        accepted=platt_brier<raw_brier
        final=None;final_r=None
        if accepted:final,final_r=calfit(cp,y,ca.row_id.to_numpy())
        calibrated=final.predict_proba(logit(cp))[:,1] if accepted else cp
        artifact=w/"pilot-model.joblib";joblib.dump(dict(model=model,calibrator=final),artifact)
        artifact_hash=digest(artifact)
        require(digest(artifact)==artifact_hash and digest(source)==pins["results/session_risk/session_features.parquet"],"artifact/source verification")
        result=dict(scope="new isolated selected HGB fit and Platt calibration on historical exposed sessions; temporal roles, not independent station groups",
            prepared_table_sha256=digest(source),raw_archive_sha256=pins["data/transactions_source/Dataset.zip"],roles=rec,
            actual_model_fits=1,actual_calibrator_fits=1+int(accepted),selection_prediction_sha256=nh(vp),calibration_prediction_sha256=nh(cp),
            calibration_midpoint=str(mid),early_calibration=early_r,later_calibration_rows=int(second.sum()),later_raw_brier=raw_brier,later_platt_brier=platt_brier,
            calibration_accepted=bool(accepted),final_calibration=final_r,calibrated_prediction_sha256=nh(calibrated),artifact_sha256=artifact_hash,
            source_posts_seen_in_train=int(parts["test"]["Charging Post ID"].isin(parts["train"]["Charging Post ID"]).sum()),
            candidate_selection_executed=False,alert_threshold_selection_executed=False,heldout_scoring_executed=False,artifacts_retained=False,
            historical_artifacts_replaced=False,physical_identity_verified=False,scientific_acceptance=False)
        with out.open("x") as f:json.dump(result,f,indent=2,allow_nan=False)
        print(json.dumps(result,indent=2,allow_nan=False),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);main(p.parse_args().output)
