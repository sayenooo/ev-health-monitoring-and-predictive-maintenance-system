"""P0.4: independent retained Motor split membership and causal feature audit.
Reads frozen gzip tables, not model fitting. Source IDs are not proof of field identity.
"""
import gzip
import hashlib
import io
import json
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]/"components/motor"
ROLES={"fit","tuning","calibration","test"}
BASE=["horizontal_centered_rms","vertical_centered_rms","horizontal_kurtosis","vertical_kurtosis","horizontal_crest_factor","vertical_crest_factor","rpm","force_n"]
FEATURES=BASE+[f"{axis}_log_rms_lag{n}" for axis in ("horizontal","vertical") for n in (1,3,5)]+[f"{axis}_log_rms_{s}" for axis in ("horizontal","vertical") for s in ("slope50s","std6")]

def require(flag, msg):
    if not flag: raise ValueError(msg)

def read(name, manifest):
    raw=gzip.decompress((ROOT/(name+".gz")).read_bytes())
    require(hashlib.sha256(raw).hexdigest()==manifest[name],"retained hash mismatch "+name)
    return pd.read_csv(io.BytesIO(raw))

def roles_audit(card, observed):
    universe=set(observed)
    require(universe==set(card["planned_bearings"]),"cohort mismatch")
    tested=[]; result=[]
    for fold,roles in enumerate(card["split"],1):
        require(set(roles)==ROLES,"unexpected role")
        flat=[b for values in roles.values() for b in values]
        require(len(flat)==len(set(flat)) and set(flat)==universe,"overlap or missing bearing")
        require(all(roles.values()),"empty role")
        tested.extend(roles["test"])
        result.append(dict(fold=fold,role_counts={k:len(v) for k,v in roles.items()},test_bearings=roles["test"]))
    require(len(tested)==len(set(tested)) and set(tested)==universe,"test assignment not exactly once")
    return result

def keys(df,cols):
    require(not df[cols].isna().any().any(),"null key")
    require(not df.duplicated(cols).any(),"duplicate keys")
    return set(df[cols].itertuples(index=False,name=None))

def audit():
    m=json.loads((ROOT/"PUBLISHED_SOURCE_HASHES.json").read_text())
    a=read("results/full_ingestion/paderborn_features.csv",m)
    ap=read("results/models/A_heldout_replay.csv",m)
    b=read("results/full_ingestion/pronostia_features.csv",m)
    bs=read("results/models/B_causal_samples.csv",m)
    bp=read("results/models/B_heldout_forecasts.csv",m)
    cards=json.loads((ROOT/"results/motor_task_cards.json").read_text())
    ar=roles_audit(cards[0],a.bearing_id.unique())
    br=roles_audit(cards[1],b.bearing_id.unique())
    akeys=keys(a,["bearing_id","source_member"])
    require(len(a)==952,"A count")
    require(set(ap.branch)=={"currents","vibration","fusion"},"A branches")
    for branch,g in ap.groupby("branch"):
        require(keys(g,["bearing_id","source_member"])==akeys,"A heldout coverage")
        for fold,roles in enumerate(cards[0]["split"],1):
            expected=a[a.bearing_id.isin(roles["test"])]
            got=g[g.fold==fold]
            require(keys(got,["bearing_id","source_member"])==keys(expected,["bearing_id","source_member"]),"A wrong fold")
            joined=got.merge(expected[["bearing_id","source_member","label"]],on=["bearing_id","source_member"],validate="one_to_one")
            require((joined.label_x==joined.label_y).all(),"A label mismatch")
    require(len(b)==7532,"B raw count")
    keys(b,["bearing_id","elapsed_s"])
    independent=[]
    for bearing,g in b.groupby("bearing_id"):
        g=g.sort_values("elapsed_s").copy()
        for axis in ("horizontal","vertical"):
            y=np.log1p(g[axis+"_centered_rms"])
            for lag in (1,3,5):g[f"{axis}_log_rms_lag{lag}"]=y.shift(lag)
            g[f"{axis}_log_rms_slope50s"]=(y-y.shift(5))/50
            g[f"{axis}_log_rms_std6"]=y.rolling(6).std()
        good=g.elapsed_s.diff().sub(10).abs().le(.01).rolling(5).sum().eq(5)
        good &= g[BASE].apply(np.isfinite).all(axis=1).rolling(6).sum().eq(6)
        good &= g[BASE[:2]].gt(0).all(axis=1).rolling(6).sum().eq(6)
        g["target_time_s"]=g.elapsed_s+300
        g["target_log_rms"]=g.target_time_s.map(np.log1p(g.set_index("elapsed_s").horizontal_centered_rms))
        independent.append(g.loc[good & g.target_log_rms.notna()])
    v=pd.concat(independent)
    k=["bearing_id","elapsed_s"]
    require(keys(v,k)==keys(bs,k)==keys(bp,k),"B eligible origin inventory")
    j=v.merge(bs,on=k,validate="one_to_one",suffixes=("_raw","_saved"))
    errors={}
    for c in FEATURES+["target_log_rms","target_time_s"]:
        x=j[c+"_raw"].to_numpy(float);y=j[c+"_saved"].to_numpy(float)
        require(np.allclose(x,y,atol=1e-9,rtol=1e-9),"B feature mismatch "+c)
        errors[c]=float(np.max(np.abs(x-y)))
    for fold,roles in enumerate(cards[1]["split"],1):
        expected=bs[bs.bearing_id.isin(roles["test"])]
        got=bp[bp.fold==fold]
        require(keys(expected,k)==keys(got,k),"B wrong fold")
        j=got.merge(expected[k+["target_log_rms","target_time_s"]],on=k,validate="one_to_one",suffixes=("_pred","_saved"))
        require(np.allclose(j.true_log_rms,j.target_log_rms,atol=1e-12),"B truth mismatch")
        require(np.allclose(j.target_time_s_pred-j.elapsed_s,300) and np.allclose(j.target_time_s_pred,j.target_time_s_saved),"B target timing")
    return dict(status="PASS_SCOPED",verified_frozen_tables=5,A_source_rows=len(a),A_prediction_rows=len(ap),A_folds=ar,
        B_source_rows=len(b),B_eligible_origins=len(bs),B_prediction_rows=len(bp),B_folds=br,
        B_features=len(FEATURES),B_feature_values_checked=len(bs)*len(FEATURES),B_max_errors=errors,
        role_overlap=0,model_retrained=False,physical_EV_independence_verified=False,
        actual_serialized_model_training_membership_attested=False,scope="retained source keys, declared split and heldout outputs; independent causal feature recomputation")

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    d=audit();a.output.write_text(json.dumps(d,indent=2,allow_nan=False))
    print(json.dumps(d,indent=2,allow_nan=False),flush=True)
