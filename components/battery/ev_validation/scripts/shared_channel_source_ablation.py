"""Development-only source-transfer ablation, no EVBattery records or outcomes.

Compare original 324 features with 288 features excluding ambiguous volt.
Fixed estimators, whole-source holdout and normal-only source-side calibration.
All NC2023 vehicles already exposed; no scientific acceptance or model export.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import numpy as np
import pandas as pd
from strict_calibration_v14 import ROOT, PROTOCOL, BRANDS, estimator, require
from develop_profiles_v7 import cut, metrics

SEED=20261211
EXPECTED={"brand1":198,"brand2":49,"brand3":100}
CHANNELS={"volt","current","soc","max_single_volt","min_single_volt","max_temp",
          "min_temp","cell_voltage_spread","temperature_spread"}
STATS={"mean","std","min","max","q25","median","q75","first","last","delta","mean_abs_diff","std_diff"}
AGG={"median","iqr","q90"}

def contracts(names):
    expected={f"{agg}__{channel}__{stat}" for agg in AGG for channel in CHANNELS for stat in STATS}
    require(len(names)==324 and set(names)==expected,"historical feature schema mismatch")
    safe=[n for n in names if n.split("__")[1]!="volt"]
    require(len(safe)==288,"shared feature schema mismatch")
    return {"historical_324_diagnostic_only":names,"shared_288_candidate":safe}

def load_development():
    protocol=json.loads(PROTOCOL.read_text())
    for name,pin in protocol["hashes"].items():
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==pin,"pinned data changed")
    names=json.loads((ROOT/"data/processed/vehicle_feature_names.json").read_text())
    views=contracts(names)
    frames=[]
    for brand in BRANDS:
        d=pd.read_csv(ROOT/f"data/processed/{brand}_vehicle_features.csv").sort_values("car")
        require(len(d)==EXPECTED[brand] and d.car.is_unique and set(d.label)=={0,1},"source inventory")
        require(np.isfinite(d[names].to_numpy(float)).all(),"nonfinite data")
        d["profile"]=brand
        frames.append(d)
    return pd.concat(frames,ignore_index=True),views

def roles(data,held):
    training=data[data.profile!=held]
    test=data[data.profile==held]
    cal_ids=[]
    for i,brand in enumerate(BRANDS):
        if brand==held:continue
        normals=training[(training.profile==brand)&(training.label==0)].index.to_numpy().copy()
        np.random.default_rng(SEED+100*BRANDS.index(held)+i).shuffle(normals)
        n=max(9,math.ceil(.35*len(normals)))
        require(len(normals)-n>=4,"insufficient normal fit")
        cal_ids.extend(normals[:n])
    cal=training.loc[cal_ids]
    fit=training.drop(index=cal_ids)
    require(cal.label.eq(0).all() and set(fit.label)=={0,1} and set(test.label)=={0,1},"invalid class roles")
    require(len(set(fit.index)|set(cal.index)|set(test.index))==len(data)
            and len(fit)+len(cal)+len(test)==len(data),"overlapping roles")
    require(held not in set(fit.profile)|set(cal.profile),"held source leaked")
    return fit,cal,test

def run():
    data,views=load_development()
    results=[]
    for held in BRANDS:
        fit,cal,test=roles(data,held)
        for view,names in views.items():
            for method in ("old__logistic","old__et"):
                model=estimator(method).fit(fit[names].to_numpy(float),fit.label)
                cs=model.predict_proba(cal[names].to_numpy(float))[:,1]
                scores=model.predict_proba(test[names].to_numpy(float))[:,1]
                threshold=cut(cs)
                require(np.isfinite(threshold),"invalid threshold")
                m=metrics(test.label,scores,scores>threshold)
                results.append(dict(held_source=held,view=view,feature_count=len(names),method=method,
                    fit_vehicles=len(fit),calibration_normal_vehicles=len(cal),threshold=threshold,
                    **m,numeric_gates_met=bool(m["auc"]>=.75 and m["recall"]>=.70 and m["fpr"]<=.10 and m["AP"]>m["prevalence"])))
    require(len(results)==12,"unexpected experiment count")
    return dict(status="NC2023_DISCLOSED_DEVELOPMENT_ABLATION_ONLY",released_vehicles=len(data),
        held_source_folds=3,model_fits=12,seed=SEED,results=results,
        evbattery_outcomes_read=False,evbattery_features_read=False,external_evaluation=False,
        physical_independence_verified=False,model_promotion=False,scientific_acceptance=False,
        interpretation="Feature compatibility does not prove same target, physical independence, or deployability. No candidate selected by this report.")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if a.output.exists():raise ValueError("fresh output required")
    result=run()
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(result,f,indent=2,allow_nan=False)
        f.write("\n")
    print(json.dumps(result,indent=2,allow_nan=False))
