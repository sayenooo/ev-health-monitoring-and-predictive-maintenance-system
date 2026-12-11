"""Rebuild frozen thermal data only. No model training or raw-data publication."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
COMP=ROOT/"components/thermal"
def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()

def run(output):
    frozen=json.loads((COMP/"reference/runtime_sources.json").read_text())
    manifest=json.loads((COMP/"data/source_manifest.json").read_text())
    with tempfile.TemporaryDirectory(prefix="thermal-raw-") as tmp:
        w=Path(tmp)
        for d in ("scripts","data"):shutil.copytree(COMP/d,w/d)
        shutil.copy2(COMP/"protocol.json",w/"protocol.json")
        for rel in ("protocol.json","data/source_manifest.json"):
            if sha(w/rel)!=frozen["files_sha256"][rel]:raise ValueError("frozen protocol mismatch "+rel)
        (w/"results").mkdir();(w/"data/processed").mkdir(exist_ok=True)
        sys.path.insert(0,str(w/"scripts"))
        import fetch_sources
        import run_thermal as original
        fetch_sources.main()
        sources=[]
        for m in manifest:
            p=w/m["path"]
            if p.stat().st_size!=m["bytes"] or sha(p)!=m["sha256"]:raise ValueError("source identity mismatch")
            sources.append(dict(asset_id=m["asset_id"],bytes=p.stat().st_size,sha256=sha(p),source_url=m["url"]))
        grid=original.build_data()
        samples=original.samples(grid)
        actual={}
        for session,g in grid.groupby("session_id",sort=True):
            actual[session]=[pd.Timestamp(g.time.min()).isoformat(),pd.Timestamp(g.time.max()).isoformat()]
        expected={k:v[1:] for k,v in frozen["sessions"].items()}
        source_audit=pd.read_csv(w/"results/source_audit.csv").to_dict("records")
        signal_audit=pd.read_csv(w/"results/signal_audit.csv").to_dict("records")
        raw_rows=sum(x["raw_rows"] for x in source_audit)
        grid_hash=sha(w/"data/processed/thermal_grid_10s.parquet")
        ref_hash=frozen["files_sha256"]["data/processed/thermal_grid_10s.parquet"]
        if samples.duplicated(["asset_id","session_id","time","horizon_s"]).any():raise ValueError("duplicate target origin")
        z=dict(status="THERMAL_RAW_GRID_AUDIT",source_commit=original.CFG["commit"],sources=sources,raw_rows=raw_rows,grid_rows=len(grid),sessions=len(actual),historical_session_grid_bounds_match=actual==expected,
               grid_sha256=grid_hash,expected_grid_sha256=ref_hash,grid_byte_match=grid_hash==ref_hash,
               target_eligible_samples=len(samples),samples_by_horizon={str(k):int(v) for k,v in samples.groupby("horizon_s").size().items()},
               source_audit=source_audit,signal_audit=signal_audit,causal_checks=original.CHECKS,
               historical_model_predictions_recomputed=False,models_retrained=False,verified_cooling_fault_labels=False,field_fault_validation=False,scientific_acceptance=False)
        with output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False,default=str)
        print(json.dumps(z,indent=2,allow_nan=False,default=str),flush=True)
        if raw_rows!=12979804 or actual!=expected or len(samples)!=169208 or grid_hash!=ref_hash:raise SystemExit(2)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
