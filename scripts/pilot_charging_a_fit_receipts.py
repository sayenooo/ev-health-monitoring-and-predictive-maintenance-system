"""Charging A prospective persistence receipts and fixed historical RF fold 2.
Uses pinned trial membership; original condition-group manifest is unavailable.
No new candidate selection or heldout scoring.
"""
import argparse,hashlib,json,shutil,subprocess,sys,tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from healthcar.fit_receipts import digest,require,manifest,fit_with_receipt,verify_artifact

ROOT=Path(__file__).resolve().parents[1]
COMP=ROOT/"components/charging"
def ph(x):return hashlib.sha256(np.ascontiguousarray(x,dtype="<f8").tobytes()).hexdigest()
def calibration(original,part,pred):
    err=np.abs(part.truth.to_numpy()-pred)
    q90=original.quantile(err,.9)
    for qt in original.C["episodes"]["quantiles"]:
        threshold=max(.2,original.quantile(err,qt))
        events=original.episodes(part,pred,threshold)
        rate=len(events)/(len(part)*.1/60)
        if rate<=1:break
    return dict(prediction_sha256=ph(pred),q90_a=q90,threshold_a=threshold,threshold_quantile=qt,
                calibration_episodes_per_minute=rate,budget_met=bool(rate<=1))
def main(out):
    frozen=json.loads((COMP/"reference/runtime_sources.json").read_text());pins=frozen["files_sha256"];trials=frozen["trials"]
    decision=ROOT/"reports/f03_selection_calibration_20261210/README.md"
    require("RF fold 2 validation gain 6.629%" in decision.read_text(),"historical selection source")
    with tempfile.TemporaryDirectory(prefix="charging-a-fit-") as tmp:
        w=Path(tmp)
        for name in ("scripts","data"):shutil.copytree(COMP/name,w/name)
        shutil.copy2(COMP/"monitoring_protocol.json",w/"monitoring_protocol.json")
        for rel in ("monitoring_protocol.json","data/source_manifest.json"):require(digest(w/rel)==pins[rel],"protocol pin")
        for script in ("fetch_sources.py","audit_and_prepare.py"):
            subprocess.run([sys.executable,str(w/"scripts"/script)],check=True)
        source=w/"data/processed/charging_grid_100ms.parquet"
        require(digest(source)==pins["data/processed/charging_grid_100ms.parquet"],"grid pin")
        inv=pd.read_csv(w/"results/raw_file_audit.csv")
        m=inv[inv.trial_id.isin(trials)].copy();require(len(inv)==313 and len(m)==len(trials)==238 and not m.trial_id.duplicated().any(),"trial inventory")
        m["fold"]=m.trial_id.map(lambda k:trials[k]["fold"])
        for r in m.itertuples():
            require(r.path==trials[r.trial_id]["path"] and r.sha256==trials[r.trial_id]["sha256"],"retained trial pin")
        require(not m.core_fingerprint.duplicated().any(),"duplicate whole trial")
        grid=pd.read_parquet(source);grid=grid[grid.trial_id.isin(trials)].merge(m[["trial_id","fold","category","event_start_s","duration_s"]],on="trial_id",validate="many_to_one")
        sys.path.insert(0,str(w/"scripts"));import run_monitoring as original
        original.O.mkdir(parents=True,exist_ok=True)
        data=original.samples(grid)
        require(len(data)==200727,"eligible origin inventory")
        keys=["trial_id","time_s","target_time_s"];features=original.F
        receipts=[]
        for fold in range(4):
            parts={k:data[data.fold==v].copy() for k,v in dict(fit=(fold+3)%4,tuning=(fold+1)%4,calibration=(fold+2)%4,test=fold).items()}
            sets=[set(v.trial_id) for v in parts.values()]
            require(all(not a&b for i,a in enumerate(sets) for b in sets[i+1:]),"trial overlap")
            require(sum(len(v) for v in parts.values())==len(data),"role coverage")
            ca=parts["calibration"];va=parts["tuning"]
            baseline=dict(method="persistence",fit_invoked=False,roles={k:manifest(v,keys,features,"truth","trial_id")[0] for k,v in parts.items()},
                          selection_prediction_sha256=ph(va.current.to_numpy(float)),calibration=calibration(original,ca,ca.current.to_numpy(float)))
            record=dict(fold=fold,prospective_reference=baseline,historical_selected_method="random_forest_delta" if fold==2 else "persistence")
            if fold==2:
                model=RandomForestRegressor(n_estimators=100,min_samples_leaf=15,max_features=1.,random_state=2026,n_jobs=1)
                artifact=w/"historical-fold2-pilot.joblib"
                receipt=fit_with_receipt(model,parts["fit"],ca,parts["test"],tuning=va,features=features,target="delta",key_columns=keys,
                                        group_column="trial_id",artifact_path=artifact,source_path=source,run_id="Charging-A-fold2-RF")
                require(verify_artifact(receipt,artifact,source),"artifact verification")
                vp=original.predict("random_forest_delta",model,va)
                cp=original.predict("random_forest_delta",model,ca)
                record["historical_rf_pilot"]=dict(fit_receipt=receipt,selection_prediction_sha256=ph(vp),calibration=calibration(original,ca,cp),
                                                    artifact_verified_in_execution=True)
            receipts.append(record)
        result=dict(scope="isolated prospective persistence references and historically selected RF fold 2; retained trial groups only; no historical condition manifest or test scoring",
                    source_grid_sha256=digest(source),decision_report_sha256=digest(decision),retained_trials=238,eligible_origins=len(data),
                    actual_model_fits=1,baseline_runs=4,calibration_rules_executed=5,receipts=receipts,condition_group_manifest_verified=False,
                    heldout_scoring_executed=False,candidate_selection_executed=False,physical_identity_verified=False,upstream_interpolation_resolved=False,
                    artifacts_retained=False,historical_artifacts_replaced=False,scientific_acceptance=False)
        with out.open("x") as f:json.dump(result,f,indent=2,allow_nan=False)
        # Full receipt is in workflow artifact; print aggregate only.
        summary={k:v for k,v in result.items() if k!="receipts"}
        summary["folds"]=[dict(fold=r["fold"],historical_selected_method=r["historical_selected_method"],
            baseline_role_rows={k:v["rows"] for k,v in r["prospective_reference"]["roles"].items()},
            baseline_calibration=r["prospective_reference"]["calibration"],
            rf_fit=r.get("historical_rf_pilot",{})) for r in receipts]
        print(json.dumps(summary,indent=2,allow_nan=False),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);main(p.parse_args().output)
