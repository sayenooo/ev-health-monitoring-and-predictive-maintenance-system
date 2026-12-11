"""Fit a new research-only candidate from previously exposed development data.
No external data, no test evaluation, no production promotion.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import platform
import joblib
import numpy as np
import pandas as pd
import sklearn
from strict_calibration_v14 import ROOT,PROTOCOL,BRANDS,METHODS,require,keys,partition,inner_roles,estimator
from develop_profiles_v7 import roles,cut
from develop_profiles_v9 import rank_candidates

# Fixed before execution; all source EVs were previously exposed.
SEED=20261211

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def canonical(obj):
    return json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n"

def run(out):
    protocol=json.loads(PROTOCOL.read_text())
    require(protocol["promotion_allowed"] is False and protocol["fresh_independent_cohort"] is False,"development only")
    for rel,pin in protocol["hashes"].items():require(sha(ROOT/rel)==pin,"source changed: "+rel)
    names=json.loads((ROOT/"data/processed/vehicle_feature_names.json").read_text())
    require(len(names)==324 and len(set(names))==324,"feature contract changed")
    require(not set(names)&{"car","label","source","timestamp","mileage","snippets_available","snippets_sampled"},"identifier feature")
    out.mkdir(parents=True,exist_ok=False)
    summaries=[]
    for i,brand in enumerate(BRANDS):
        data=pd.read_csv(ROOT/f"data/processed/{brand}_vehicle_features.csv").sort_values("car").reset_index(drop=True)
        require(data.label.isin([0,1]).all() and np.isfinite(data[names].to_numpy(float)).all(),"invalid development values")
        fit,cal=roles(data,SEED+i)
        partition((fit,cal),keys(data))
        inner=list(inner_roles(fit,protocol["inner_folds"][brand],SEED+1000*i))
        require(all(not keys(cal)&keys(x) for _,*parts in inner for x in parts),"reserved calibration leakage")
        def x(f):return f[names].to_numpy(float)
        rows=[]
        for j,train,ic,val in inner:
            for method in METHODS:
                m=estimator(method).fit(x(train),train.label)
                cs=m.predict_proba(x(ic))[:,1];vs=m.predict_proba(x(val))[:,1]
                threshold=cut(cs);require(np.isfinite(threshold),"inner threshold")
                rows.extend(dict(inner=j,method=method,car=int(c),label=int(y),score=float(s),predicted_anomaly=int(s>threshold)) for c,y,s in zip(val.car,val.label,vs))
        ranking=rank_candidates(pd.DataFrame(rows))
        method=str(ranking.iloc[0].method)
        model=estimator(method).fit(x(fit),fit.label)
        cs=np.sort(model.predict_proba(x(cal))[:,1])
        threshold=cut(cs);require(np.isfinite(threshold),"final threshold")
        # Serialize ONLY locally created trusted estimator. Never load user supplied pickle.
        artifact=out/f"{brand}.joblib"
        joblib.dump(model,artifact,compress=3)
        digest=sha(artifact)
        require(sha(artifact)==digest,"artifact changed before own roundtrip")
        restored=joblib.load(artifact)
        require(np.array_equal(restored.predict_proba(x(cal)),model.predict_proba(x(cal))),"roundtrip prediction mismatch")
        meta=dict(profile=brand,method=method,fit_evs=len(fit),calibration_evs=len(cal),
             final_calibration_normals_only=True,fit_calibration_overlap=0,
             inner_calibration_overlap=0,inner_fits=len(inner)*len(METHODS),
             inner_selection_feasible=bool(ranking.iloc[0].feasible),
             threshold=float(threshold),decision="raw probability strictly > threshold",
             tail_score="1-(1+count(calibration_scores>=raw_probability))/(n+1)",
             calibration_scores=cs.tolist(),artifact=artifact.name,artifact_sha256=digest,
             own_serialization_roundtrip_verified=True)
        (out/f"{brand}.json").write_text(canonical(meta))
        summaries.append({k:v for k,v in meta.items() if k!="calibration_scores"})
    require(sum(x["fit_evs"]+x["calibration_evs"] for x in summaries)==347,"development cohort size")
    result=dict(status="FROZEN_RESEARCH_CANDIDATE_ONLY",source_evs=347,profiles=summaries,
      feature_names_sha256=protocol["hashes"]["data/processed/vehicle_feature_names.json"],
      feature_names=names,source_hashes=protocol["hashes"],seed=SEED,
      versions=dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,sklearn=sklearn.__version__,joblib=joblib.__version__),
      script_sha256=sha(Path(__file__)),selection_protocol_sha256=sha(PROTOCOL),
      external_cohort_accessed=False,external_evaluation_performed=False,independent_final_test=False,
      raw_external_preprocessing_verified=False,unknown_profile_policy="ABSTAIN",
      missing_or_invalid_features_policy="ABSTAIN",
      abstentions_retained_in_future_test_denominators=True,
      production_enabled=False,promotion_allowed=False,
      all_prior_v14_recall_gates_failed=True)
    (out/"manifest.json").write_text(canonical(result))
    print(canonical({k:v for k,v in result.items() if k!="feature_names"}),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
