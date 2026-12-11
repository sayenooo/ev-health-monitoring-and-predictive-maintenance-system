"""Research-only duplicate sensitivity, preserving historical artifacts and physical-bearing roles."""
import argparse
import gzip
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import recall_score

ROOT=Path(__file__).resolve().parents[1]
MOTOR=ROOT/"components/motor"
sys.path.insert(0,str(MOTOR/"scripts"))
from train_motor_models import CARDS, candidates_a, scores_a, calibrate_a, f1, weights

def run(output):
    receipt=json.loads((MOTOR/"results/paderborn_full_raw_parity_20261211.json").read_text())
    if not receipt["complete"] or not receipt["all_features_match"]:raise ValueError("unverified raw receipt")
    raw=gzip.decompress((MOTOR/"results/full_ingestion/paderborn_features.csv.gz").read_bytes())
    frozen=json.loads((MOTOR/"PUBLISHED_SOURCE_HASHES.json").read_text())
    if hashlib.sha256(raw).hexdigest()!=frozen["results/full_ingestion/paderborn_features.csv"]:raise ValueError("feature hash mismatch")
    import io
    data=pd.read_csv(io.BytesIO(raw))
    groups=[g for x in receipt["bearings"] for g in x["exact_retained_window_duplicate_groups"]]
    remove=set()
    for group in groups:
        rows=data[data.source_member.isin(group)]
        if len(rows)!=len(group) or rows.bearing_id.nunique()!=1 or rows.condition_id.nunique()!=1 or rows.label.nunique()!=1:
            raise ValueError("duplicate group context mismatch")
        remove.update(sorted(group)[1:])
    clean=data[~data.source_member.isin(remove)].copy()
    if len(data)!=952 or len(clean)!=948 or len(groups)!=3:raise ValueError("unexpected cohort size")
    features=[x for x in data if x.startswith(("phase_current_","vibration_1_"))]
    context=["nominal_rpm","nominal_torque_nm","nominal_force_n"]
    branches={"currents":[x for x in features if x.startswith("phase_current_")]+context,"vibration":[x for x in features if x.startswith("vibration_1_")]+context,"fusion":features+context}
    order=["majority","rms_threshold","logistic","svm","random_forest"]
    results=[]; predictions={}
    for name,cohort in [("original",data),("deduplicated",clean)]:
        for fold,roles in enumerate(CARDS[0]["split"],1):
            sets=list(map(set,roles.values()))
            if sum(map(len,sets))!=len(set.union(*sets)):raise ValueError("overlap in frozen roles")
            parts={k:cohort[cohort.bearing_id.isin(v)].copy() for k,v in roles.items()}
            test=clean[clean.bearing_id.isin(roles["test"])].copy()
            for branch,feat in branches.items():
                rms="phase_current_1_centered_rms" if branch=="currents" else "vibration_1_centered_rms"
                models=candidates_a(parts["fit"],feat,rms)
                tune={k:f1(parts["tuning"],scores_a(v,parts["tuning"])>=v["default"]) for k,v in models.items()}
                selected=max(order,key=lambda k:(tune[k],-order.index(k)))
                final=candidates_a(pd.concat([parts["fit"],parts["tuning"]],ignore_index=True),feat,rms)[selected]
                threshold=calibrate_a(final,parts["calibration"])
                pred=(scores_a(final,test)>=threshold).astype(int)
                z=test[["bearing_id","source_member","label"]].copy();z["prediction"]=pred
                predictions.setdefault((name,branch),[]).append(z)
                results.append(dict(cohort=name,fold=fold,branch=branch,selected=selected,threshold=threshold,matched_test_n=len(test),fit_n=len(parts["fit"]),tuning_n=len(parts["tuning"]),calibration_n=len(parts["calibration"]),macro_f1=f1(test,pred),damage_recall=float(recall_score(test.label,pred,sample_weight=weights(test),zero_division=0))))
    aggregate={}
    for branch in branches:
        a=pd.concat(predictions[("original",branch)]);b=pd.concat(predictions[("deduplicated",branch)])
        if len(a)!=948 or len(b)!=948 or a.source_member.duplicated().any() or b.source_member.duplicated().any():raise ValueError("held-out coverage mismatch")
        matched=a.merge(b,on=["bearing_id","source_member","label"],suffixes=("_original","_deduplicated"),validate="one_to_one")
        if len(matched)!=948:raise ValueError("test keys mismatch")
        metrics={}
        for name in ("original","deduplicated"):
            p=matched["prediction_"+name]
            metrics[name]=dict(macro_f1=f1(matched,p),damage_recall=float(recall_score(matched.label,p,sample_weight=weights(matched),zero_division=0)))
        aggregate[branch]={**metrics,"delta_macro_f1":metrics["deduplicated"]["macro_f1"]-metrics["original"]["macro_f1"],"delta_damage_recall":metrics["deduplicated"]["damage_recall"]-metrics["original"]["damage_recall"],"changed_predictions":int((matched.prediction_original!=matched.prediction_deduplicated).sum())}
    z=dict(status="MOTOR_A_MATCHED_DUPLICATE_SENSITIVITY",original_rows=len(data),deduplicated_rows=len(clean),removed_members=sorted(remove),groups=groups,matched_heldout_rows=948,aggregate=aggregate,folds=results,cross_bearing_duplicates_checked=False,model_retrained_for_sensitivity=True,original_models_replaced=False,field_validated=False,scientific_acceptance=False)
    with output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
