"""Prospective Thermal RF fit receipt pilot on the twelve historically RF forecast folds.
No selection or heldout scoring; no archived model loading or replacement.
"""
import argparse,hashlib,json,shutil,sys,tempfile
from pathlib import Path
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from healthcar.fit_receipts import fit_with_receipt,verify_artifact,digest
from audit_thermal_p04_reconstructed_roles import ROOT,COMP,VEH,EXPECTED,require

def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    pins=json.loads((COMP/"reference/runtime_sources.json").read_text())["files_sha256"]
    historical=COMP/"evidence/research_report_ru.md"
    require("на остальных горизонтах RF" in historical.read_text(),"historical forecast selection source")
    with tempfile.TemporaryDirectory(prefix="thermal-fit-") as tmp:
        w=Path(tmp)
        for d in ("scripts","data"):shutil.copytree(COMP/d,w/d)
        shutil.copy2(COMP/"protocol.json",w/"protocol.json")
        for rel in ("protocol.json","data/source_manifest.json"):require(digest(w/rel)==pins[rel],"source protocol hash")
        (w/"results").mkdir();(w/"data/processed").mkdir(exist_ok=True)
        sys.path.insert(0,str(w/"scripts"))
        import fetch_sources,run_thermal as original
        fetch_sources.main()
        for asset in VEH:
            rel=f"data/raw/{asset}.parquet";require(digest(w/rel)==pins[rel],"raw hash")
        grid=original.build_data()
        source=w/"data/processed/thermal_grid_10s.parquet"
        require(digest(source)==pins["data/processed/thermal_grid_10s.parquet"],"grid pin")
        data=original.samples(grid)
        receipts=[]
        for i,test in enumerate(VEH):
            role=VEH[(i+1)%len(VEH)];train_assets=set(VEH)-{test,role}
            for h in (30,60,120):
                d=data[data.horizon_s==h]
                require(len(d)==EXPECTED[h],"historical horizon inventory")
                tr=d[d.asset_id.isin(train_assets)].copy()
                v=d[d.asset_id==role].copy()
                te=d[d.asset_id==test].copy()
                starts=v.groupby("session_id").time.min()
                require(not starts.duplicated().any(),"ambiguous session order")
                ordered=starts.sort_values().index.tolist()
                va=v[v.session_id.isin(ordered[::2])].copy()
                ca=v[v.session_id.isin(ordered[1::2])].copy()
                require(set(tr.asset_id)==train_assets and set(te.asset_id)=={test} and set(va.asset_id)==set(ca.asset_id)=={role},"asset partition")
                require(len(tr)+len(va)+len(ca)+len(te)==len(d),"partition inventory")
                require(d.groupby("session_id").asset_id.nunique().eq(1).all(),"session alias")
                model=RandomForestRegressor(n_estimators=100,min_samples_leaf=15,max_features=1.,random_state=2026,n_jobs=1)
                tag=f"Thermal-{test}-h{h}"
                artifact=w/(tag+".joblib")
                r=fit_with_receipt(model,tr,ca,te,tuning=va,features=original.FEATURES,target="delta",
                    key_columns=["asset_id","session_id","time","target_time"],group_column="session_id",
                    artifact_path=artifact,source_path=source,run_id=tag)
                require(verify_artifact(r,artifact,source),"artifact verification")
                vp=original.predict("random_forest_delta",model,va,h)
                cp=original.predict("random_forest_delta",model,ca,h)
                require(np.isfinite(vp).all() and np.isfinite(cp).all(),"nonfinite forecast")
                q=original.quantile(np.abs(ca.truth.to_numpy()-cp),.9)
                require(np.isfinite(q),"invalid calibration")
                def ph(x):return hashlib.sha256(np.ascontiguousarray(x,dtype="<f8").tobytes()).hexdigest()
                # The full receipt includes source-scoped session identifiers, not raw features.
                receipts.append(dict(run_id=tag,fit_receipt=r,train_assets=sorted(train_assets),selection_calibration_asset=role,test_asset=test,
                    selection_prediction_sha256=ph(vp),calibration_prediction_sha256=ph(cp),q90_c=q,calibration_rule_executed=True,
                    artifact_verified_in_execution=True,heldout_scoring_executed=False,actual_candidate_selection_executed=False))
        require(len(receipts)==12,"fold inventory")
        result=dict(scope="new isolated fixed Random Forest forecast fits; archived report confirms RF at 30/60/120 seconds; 10-second monitoring excluded",
                    raw_files_verified=4,source_grid_sha256=digest(source),historical_report_sha256=digest(historical),
                    receipts=receipts,actual_fits=12,calibration_rules_executed=12,
                    historical_artifacts_replaced=False,artifacts_retained=False,physical_identity_verified=False,scientific_acceptance=False)
        with a.output.open("x") as f:json.dump(result,f,indent=2,allow_nan=False)
        # Emit only aggregates (full receipt is a restricted-duration workflow artifact).
        summary={k:v for k,v in result.items() if k!="receipts"}
        summary["folds"]=[dict(run_id=r["run_id"],roles={k:{**{a:b for a,b in v.items() if a!="groups"},"group_count":len(v["groups"])} for k,v in r["fit_receipt"]["roles"].items()},model_artifact_sha256=r["fit_receipt"]["model_artifact_sha256"],q90_c=r["q90_c"],calibration_prediction_sha256=r["calibration_prediction_sha256"],selection_prediction_sha256=r["selection_prediction_sha256"],artifact_verified_in_execution=True) for r in receipts]
        print(json.dumps(summary,indent=2,allow_nan=False),flush=True)
if __name__=="__main__":main()
