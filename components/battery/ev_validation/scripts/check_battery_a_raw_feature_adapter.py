"""Historical feature parity only, no scoring and no external cohort admission."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile
import numpy as np
import pandas as pd
from restricted_source_reader import load
from battery_a_raw_feature_adapter import ROOT,CHANNELS,FeatureCensus,validate,names,require

SOURCE_SHA="afb5fb2a762cceb5627c112ed2d8d981590274e7f44239321d64384e317b4fd0"
SOURCE_SIZE=55469605
FEATURE_SHA="b0e0de8fec41591c064456fb9caae6e9e47ea89a89f7aad66d828a17b72872f5"
def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        while b:=f.read(1024**2):h.update(b)
    return h.hexdigest()

def fixtures():
    a=np.zeros((128,8),dtype=float)
    a[:,2]=50;a[:,3]=3.8;a[:,4]=3.7;a[:,5]=25;a[:,6]=24;a[:,7]=np.arange(128)*10
    cases={}
    for key,b,cols in [
        ("valid",a,CHANNELS),("wrong_columns",a,CHANNELS[::-1]),
        ("wrong_shape",a[:127],CHANNELS),("nan",np.where(np.arange(8)==0,np.nan,a),CHANNELS),
        ("wrong_clock",a*np.array([1,1,1,1,1,1,1,3]),CHANNELS),
        ("inverted_voltage",a*np.array([1,1,1,.5,1,1,1,1]),CHANNELS),
        ("inverted_temperature",a*np.array([1,1,1,1,1,.5,1,1]),CHANNELS),
        ("invalid_soc",a*np.array([1,1,3,1,1,1,1,1]),CHANNELS)]:
        try:validate(b,cols);cases[key]="ACCEPT_SCHEMA"
        except ValueError:cases[key]="REJECT"
    require(cases["valid"]=="ACCEPT_SCHEMA" and all(v=="REJECT" for k,v in cases.items() if k!="valid"),"fixture failure")
    x=FeatureCensus(CHANNELS);x.add(1,"one",a);x.add(2,"two",a.copy());q=x.finish()
    require(all(v["status"]=="ABSTAIN_INVALID_OR_EMPTY" for v in q.values()),"cross-group duplicates")
    cases["cross_group_identical_signal"]="ABSTAIN_BOTH"
    x=FeatureCensus(CHANNELS);x.add(1,"one",a);x.add(1,"bad",a[:127])
    require(x.finish()[1]["features"] is None,"invalid snippet must abstain")
    cases["partly_invalid_group"]="ABSTAIN"
    return cases

def run(source):
    cases=fixtures()
    require(source.stat().st_size==SOURCE_SIZE and sha(source)==SOURCE_SHA,"original source pin")
    reference=ROOT/"data/processed/brand3_vehicle_features.csv"
    require(sha(reference)==FEATURE_SHA,"historical feature pin")
    cols=None;n=0
    x=FeatureCensus(CHANNELS)
    with tarfile.open(source,"r|gz") as archive:
        for m in archive:
            if not m.isfile() or not m.name.endswith(".pkl") or "label/" in m.name:continue
            require(m.size<=1024**2,"pickle member budget")
            obj=load(archive.extractfile(m).read())
            if m.name.endswith("column.pkl"):
                require(cols is None,"duplicate columns")
                cols=tuple(obj);continue
            a,meta=obj
            # Metadata outcomes are not used or exported.
            x.add(int(meta["car"]),m.name,a);n+=1
    require(cols==CHANNELS and n==29598,"historical source inventory")
    out=x.finish()
    ref=pd.read_csv(reference,usecols=["car","snippets_sampled",*names()]).set_index("car",verify_integrity=True)
    require(set(out)==set(ref.index) and len(out)==100,"historical group inventory")
    errors=[];abstained=0;count_mismatch=0;failed=0
    for group,v in out.items():
        if v["features"] is None:abstained+=1;continue
        count_mismatch+=int(v["selected"]!=ref.loc[group,"snippets_sampled"])
        a=np.array(list(v["features"].values()))
        b=ref.loc[group,list(names())].to_numpy(float)
        errors.append(float(np.max(np.abs(a-b))))
        failed+=int(not np.allclose(a,b,rtol=1e-9,atol=1e-10))
    passed=abstained==count_mismatch==failed==0
    return dict(status="HISTORICAL_FEATURE_PARITY_PASS" if passed else "HISTORICAL_FEATURE_PARITY_BLOCKED",
      fixture_cases=cases,source_sha256=SOURCE_SHA,reference_sha256=FEATURE_SHA,groups=len(out),snippets=n,
      features_per_group=324,abstained_groups=abstained,sample_count_mismatch_groups=count_mismatch,
      feature_mismatch_groups=failed,max_abs_error=max(errors,default=None),rtol=1e-9,atol=1e-10,
      label_values_used=False,model_scored=False,external_cohort_accessed=False,
      raw_new_source_mapping_verified=False,independent_final_test=False,promotion_allowed=False)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();z=run(a.source)
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
    if z["status"]!="HISTORICAL_FEATURE_PARITY_PASS":raise SystemExit(2)
