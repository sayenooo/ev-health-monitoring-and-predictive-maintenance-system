"""Private local original-model demonstration. No uploads, no network, no retraining.

Requires original SHA-pinned ZIP and integration dependencies. One source
segment CUP2_00305 at +120 seconds, all 263 original target-eligible estimates
and intervals compared before issuing one historical forecast. Do not publish
private per-record values or model bytes. Historical selection only.
"""
import argparse,json,math
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from verify_thermal_full_original_numeric_replay import (
    ZIP_SHA,GRID_SHA,ARCHIVE_ROOT,FEATURES,file_sha256,sha,source_member,
    causal_features,frozen_predict,require,decode_pinned_grid)
ASSET="CUP2"
SEGMENT="CUP2_00305"
HORIZON=120
COUNT=263
def compare(predictions,references,q):
    require(len(predictions)==len(references)==COUNT,"Historical reference count")
    require(set(predictions)==set(references),"Original origin identities differ")
    require(math.isfinite(q) and q>=0,"Invalid calibration radius")
    for key,p in predictions.items():
        r=references[key]
        require(all(math.isfinite(x) for x in (p,r["value"],r["lower"],r["upper"])),"Nonfinite reference")
        require(max(abs(p-r["value"]),abs(p-q-r["lower"]),abs(p+q-r["upper"]))<=1e-9,"Original prediction/interval parity failed")
def run(archive,origin):
    import joblib
    import numpy as np
    import pandas as pd
    archive=Path(archive).resolve()
    require(archive.is_file() and file_sha256(archive)==ZIP_SHA,"Unapproved original archive")
    with ZipFile(archive) as z:
        evidence=json.loads(z.read(ARCHIVE_ROOT+"EVIDENCE_SHA256.json"))
        raw=source_member(z,"data/processed/thermal_grid_10s.parquet",evidence,20_000_000)
        require(sha(raw)==GRID_SHA,"Original grid hash")
        try:grid=pd.read_parquet(BytesIO(raw))
        except ImportError:grid=decode_pinned_grid(raw)
        g=grid[(grid.asset_id==ASSET)&(grid.session_id==SEGMENT)]
        require(len(g)==406,"Original source segment count")
        features=causal_features(g)
        # Target availability is used only to identify the historical evaluation inventory.
        allowed=np.ones(len(features),dtype=bool)
        for offset in range(HORIZON//10+1):allowed &= features.temp.shift(-offset).notna().to_numpy()
        allowed &= (features.temp_source_time.shift(-HORIZON//10)>features.time).fillna(False).to_numpy()
        allowed &= features[list(FEATURES)].notna().all(axis=1).to_numpy()
        selected=features.loc[allowed].copy()
        require(len(selected)==COUNT,"Original eligible segment count")
        member=f"results/models/{ASSET}_h{HORIZON}.joblib"
        frozen=source_member(z,member,evidence,35_000_000)
        bundle=joblib.load(BytesIO(frozen)) # Entire original ZIP and member authenticated first.
        require(bundle["test_asset"]==ASSET and bundle["horizon_s"]==HORIZON and bundle["features"]==list(FEATURES) and bundle["name"]=="random_forest_delta","Original model contract")
        q=float(bundle["q90"])
        dates=selected.time.dt.strftime("%Y-%m-%dT%H:%M:%S").tolist()
        require(len(set(dates))==COUNT,"Duplicate source origin")
        predictions=dict(zip(dates,map(float,frozen_predict(bundle,selected,HORIZON))))
        refs={};reference_hash=__import__("hashlib").sha256()
        name="results/healthcar_thermal_events.jsonl"
        require(z.namelist().count(ARCHIVE_ROOT+name)==1 and 0<z.getinfo(ARCHIVE_ROOT+name).file_size<180_000_000,"Reference inventory")
        with z.open(ARCHIVE_ROOT+name) as f:
            for line in f:
                reference_hash.update(line);r=json.loads(line)
                if r["asset_id"]==ASSET and r["horizon_s"]==HORIZON and r["issued_at"] in predictions:
                    k=r["issued_at"];require(k not in refs,"Duplicate reference")
                    refs[k]={"value":float(r["value"]),"lower":float(r["uncertainty"]["lower"]),"upper":float(r["uncertainty"]["upper"])}
        require(reference_hash.hexdigest()==evidence[name],"Reference hash")
        compare(predictions,refs,q)
        require(type(origin) is int and 0<=origin<COUNT,"Historical origin index")
        row=selected.iloc[[origin]];p=float(frozen_predict(bundle,row,HORIZON)[0]);key=dates[origin]
        require(abs(p-predictions[key])<=1e-9,"Single row parity")
        return {"scope":"Private historical laboratory-free road-temperature research replay; not live or diagnosis","asset":ASSET,"segment":SEGMENT,"origin_index":origin,"issued_at":key,"horizon_s":HORIZON,"observed_c":float(row.temp.iloc[0]),"forecast_c":p,"lower_c":p-q,"upper_c":p+q,"model":bundle["name"],"model_sha256":sha(frozen),"reference_predictions_matched":COUNT,"trained_model_inference":True,"field_validated":False,"physical_failure_probability":None}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--original-thermal-zip",type=Path,required=True);p.add_argument("--origin",type=int,default=0);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    if a.output.exists():p.error("Output must be a new private file")
    result=run(a.original_thermal_zip,a.origin)
    with a.output.open("x") as f:json.dump(result,f,indent=2,allow_nan=False)
    print("Original segment parity passed; private result written.")
if __name__=="__main__":main()
