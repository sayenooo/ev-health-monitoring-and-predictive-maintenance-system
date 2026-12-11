"""Reproduce charging data preparation without fitting or publishing raw records."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import pandas as pd
import numpy as np
import pyarrow.parquet as pq

ROOT=Path(__file__).resolve().parents[1]
COMP=ROOT/"components/charging"

def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()

def run(task,output):
    frozen=json.loads((COMP/"reference/runtime_sources.json").read_text())
    with tempfile.TemporaryDirectory(prefix="charging-raw-") as tmp:
        w=Path(tmp)
        for folder in ("scripts","data"):shutil.copytree(COMP/folder,w/folder)
        for filename in ("monitoring_protocol.json","session_risk_protocol.json"):
            shutil.copy2(COMP/filename,w/filename)
        for rel in ("monitoring_protocol.json","session_risk_protocol.json","data/source_manifest.json","data/transactions_source/source_manifest.json"):
            if sha(w/rel)!=frozen["files_sha256"][rel]:raise ValueError("frozen identity mismatch "+rel)
        def execute(name):
            subprocess.run([sys.executable,str(w/"scripts"/name)],check=True)
        if task=="A":
            execute("fetch_sources.py")
            manifest=json.loads((w/"data/source_manifest.json").read_text())
            folder=w/"data/source"
            execute("audit_and_prepare.py")
            execute("verify_preparation.py")
            summary=json.loads((w/"results/preparation_summary.json").read_text())
            checks=json.loads((w/"results/independent_verification.json").read_text())
            rel="data/processed/charging_grid_100ms.parquet"
            counts_match=summary["files"]==313 and summary["raw_rows"]==4061379
            extra=dict(independent_alignment=checks)
            extra_pass=checks["all_passed"]
        else:
            execute("fetch_session_sources.py")
            folder=w/"data/transactions_source"
            manifest=json.loads((folder/"source_manifest.json").read_text())["files"]
            execute("prepare_session_risk.py")
            summary=json.loads((w/"results/session_risk/preparation_summary.json").read_text())
            rel="results/session_risk/session_features.parquet"
            counts_match=summary["raw_rows"]==441077 and summary["valid_positive_duration"]==441072 and summary["roles"]["test"]["n"]==155841 and summary["roles"]["test"]["positive"]==17854
            df=pd.read_parquet(w/rel)
            causal=bool(((df.history_max_end_ns<df.start.astype("int64"))|df.history_max_end_ns.eq(-1)).all())
            unique=bool(not df.row_id.duplicated().any())
            sys.path.insert(0,str(w/"scripts"))
            from prepare_session_risk import load
            from verify_session_risk import reconstruct
            raw=load()
            raw=raw.loc[raw.start.notna() & raw.end.notna() & raw.duration_s.gt(0)]
            rebuilt,cols=reconstruct(raw,df)
            independently_checked={}
            for col in cols:
                x,y=df[col].to_numpy(),rebuilt[col].to_numpy()
                independently_checked[col]=bool(np.array_equal(x,y) if col in ("history_max_end_ns","has_history","previous_session_technical") else np.allclose(x,y,rtol=0,atol=1e-12))
            extra=dict(history_strictly_before_start=causal,unique_row_ids=unique,
                       independently_reconstructed_history_rows=len(df),
                       independent_history_feature_checks=independently_checked,
                       parquet_writer=pq.ParquetFile(w/rel).metadata.created_by)
            extra_pass=causal and unique and all(independently_checked.values())
        sources=[]
        for m in manifest:
            p=folder/m["name"]
            if p.stat().st_size!=m["bytes"] or sha(p)!=m["sha256"]:raise ValueError("source identity mismatch "+m["name"])
            sources.append(dict(name=m["name"],bytes=m["bytes"],sha256=m["sha256"],url=m["url"]))
        actual=sha(w/rel);expected=frozen["files_sha256"][rel]
        z=dict(status="CHARGING_RAW_PREPARATION_AUDIT",task=task,sources=sources,summary=summary,
               historical_counts_match=counts_match,prepared_path=rel,prepared_sha256=actual,
               expected_sha256=expected,prepared_byte_match=actual==expected,**extra,
               models_retrained=False,physical_failure_validated=False,scientific_acceptance=False)
        with output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
        print(json.dumps(z,indent=2,allow_nan=False),flush=True)
        if not counts_match or not extra_pass or actual!=expected:raise SystemExit(2)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--task",choices=["A","B"],required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args();run(a.task,a.output)
