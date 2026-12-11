"""Isolated Motor fit receipt pilot on frozen historical selections; no heldout scoring.
The tuning stage fits only the historical selected candidate, not a new selection.
"""
import argparse,hashlib,json,tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression,Ridge
from sklearn.ensemble import RandomForestClassifier,RandomForestRegressor
from healthcar.fit_receipts import fit_with_receipt,verify_artifact,digest,manifest
from audit_motor_split_feature_provenance import ROOT,read

def require(ok,msg):
    if not ok:raise ValueError(msg)

def factory(task,name):
    if task=="A":
        if name=="logistic":return make_pipeline(StandardScaler(),LogisticRegression(C=1,class_weight="balanced",max_iter=2000,random_state=2026))
        if name=="random_forest":return RandomForestClassifier(n_estimators=200,min_samples_leaf=3,max_features="sqrt",class_weight="balanced",random_state=2026,n_jobs=1)
    else:
        if name=="ridge":return make_pipeline(StandardScaler(),Ridge(alpha=10))
        if name=="random_forest":return RandomForestRegressor(n_estimators=160,min_samples_leaf=5,max_features=.8,random_state=2026,n_jobs=1)
    raise ValueError("unexpected historical estimator "+name)

def predict(task,model,frame,features):
    x=np.ascontiguousarray(frame[features].to_numpy(dtype="<f8"))
    y=model.predict_proba(x)[:,1] if task=="A" else model.predict(x)
    y=np.ascontiguousarray(y,dtype="<f8")
    require(np.isfinite(y).all(),"nonfinite predictions")
    return hashlib.sha256(y.tobytes()).hexdigest()

def run(out):
    pins=json.loads((ROOT/"PUBLISHED_SOURCE_HASHES.json").read_text())
    cards_path=ROOT/"results/motor_task_cards.json"
    cards=json.loads(cards_path.read_text())
    sources={"A":"results/full_ingestion/paderborn_features.csv","B":"results/models/B_causal_samples.csv"}
    data={k:read(v,pins) for k,v in sources.items()}
    a=data["A"];b=data["B"]
    require(len(a)==952 and len(b)==7315,"cohort size")
    ctx=["nominal_rpm","nominal_torque_nm","nominal_force_n"]
    af=[x for x in a if x.startswith(("phase_current_","vibration_1_"))]
    branches={"currents":[x for x in af if x.startswith("phase_current_")]+ctx,
              "vibration":[x for x in af if x.startswith("vibration_1_")]+ctx,"fusion":af+ctx}
    bf=["horizontal_centered_rms","vertical_centered_rms","horizontal_kurtosis","vertical_kurtosis","horizontal_crest_factor","vertical_crest_factor"]+[f"{axis}_log_rms_lag{lag}" for axis in ("horizontal","vertical") for lag in (1,3,5)]+[f"{axis}_log_rms_slope50s" for axis in ("horizontal","vertical")]+[f"{axis}_log_rms_std6" for axis in ("horizontal","vertical")]+["rpm","force_n"]
    receipts=[];baseline_skips=[];selection_hashes={}
    with tempfile.TemporaryDirectory(prefix="motor-fit-receipt-") as tmp:
        for task,card in zip(("A","B"),cards):
            selpath=ROOT/f"results/models/{task}_selection.csv"
            selection_hashes[task]=digest(selpath)
            selections=pd.read_csv(selpath)
            require(len(selections)==(9 if task=="A" else 6),"selection inventory")
            for row in selections.itertuples():
                name=row.selected_model;fold=int(row.fold)
                tag=f"Motor-{task}-{fold}"+(f"-{row.branch}" if task=="A" else "")
                if name in ("majority","persistence"):
                    baseline_skips.append(dict(run_id=tag,baseline=name,fit_invoked=False));continue
                roles=card["split"][fold-1]
                parts={k:data[task][data[task].bearing_id.isin(v)].copy() for k,v in roles.items()}
                sets=[set(x.bearing_id) for x in parts.values()]
                require(all(not x&y for i,x in enumerate(sets) for y in sets[i+1:]),"declared role overlap")
                feat=branches[row.branch] if task=="A" else bf
                target="label" if task=="A" else "target_log_rms"
                keys=["bearing_id","source_member" if task=="A" else "elapsed_s"]
                kw=dict(features=feat,target=target,key_columns=keys,group_column="bearing_id",source_path=ROOT/(sources[task]+".gz"))
                initial=factory(task,name);p1=Path(tmp)/(tag+"-initial.joblib")
                r1=fit_with_receipt(initial,parts["fit"],parts["calibration"],parts["test"],tuning=parts["tuning"],artifact_path=p1,run_id=tag+"-initial",**kw)
                verify_artifact(r1,p1,kw["source_path"])
                tuning_hash=predict(task,initial,parts["tuning"],feat)
                refit=pd.concat([parts["fit"],parts["tuning"]],ignore_index=True)
                final=factory(task,name);p2=Path(tmp)/(tag+"-refit.joblib")
                r2=fit_with_receipt(final,refit,parts["calibration"],parts["test"],artifact_path=p2,run_id=tag+"-refit",**kw)
                verify_artifact(r2,p2,kw["source_path"])
                calibration_hash=predict(task,final,parts["calibration"],feat)
                receipts.append(dict(run_id=tag,historical_selected_model=name,initial_fit=r1,tuning_prediction_sha256=tuning_hash,
                    final_refit=r2,calibration_prediction_sha256=calibration_hash,calibration_rule_executed=False,
                    actual_candidate_selection_executed=False,heldout_scoring_executed=False))
    require(len(receipts)==11 and len(baseline_skips)==4,"selected model inventory")
    result=dict(scope="prospective isolated fit, refit and prediction receipts only; historical model choices fixed, no actual calibration threshold selection or test scoring",
        task_cards_sha256=digest(cards_path),historical_selection_sha256=selection_hashes,receipts=receipts,baseline_skips=baseline_skips,
        historical_artifacts_replaced=False,artifacts_retained=False,scientific_acceptance=False)
    with out.open("x") as f:json.dump(result,f,indent=2,allow_nan=False)
    print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
