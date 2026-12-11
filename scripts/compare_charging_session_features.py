"""Compare private regenerated and original feature Parquet files; export aggregate diagnostics only."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT=Path(__file__).resolve().parents[1]
EXPECTED=json.loads((ROOT/"components/charging/reference/runtime_sources.json").read_text())["files_sha256"]["results/session_risk/session_features.parquet"]
def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for x in iter(lambda:f.read(1024*1024),b""):h.update(x)
    return h.hexdigest()

def compare(original,regenerated):
    if sha(original)!=EXPECTED:raise ValueError("original table SHA-256 is not the historical reference")
    a=pd.read_parquet(original);b=pd.read_parquet(regenerated)
    if list(a.columns)!=list(b.columns):raise ValueError("column order/schema mismatch")
    if a.row_id.duplicated().any() or b.row_id.duplicated().any():raise ValueError("duplicate record keys")
    if not a.row_id.equals(b.row_id):raise ValueError("historical row identity/order mismatch")
    details={}
    for col in a:
        x,y=a[col],b[col]
        same_dtype=str(x.dtype)==str(y.dtype)
        if pd.api.types.is_float_dtype(x) and pd.api.types.is_float_dtype(y):
            p,q=x.to_numpy(float),y.to_numpy(float)
            exact=(p==q)|(np.isnan(p)&np.isnan(q))
            near=np.isclose(p,q,rtol=0,atol=1e-12,equal_nan=True)
            finite=np.isfinite(p)&np.isfinite(q)
            details[col]=dict(dtype_original=str(x.dtype),dtype_regenerated=str(y.dtype),same_dtype=same_dtype,exact_mismatches=int((~exact).sum()),outside_tolerance=int((~near).sum()),max_absolute_difference=float(np.max(np.abs(p[finite]-q[finite]))) if finite.any() else None)
        else:
            exact=(x.eq(y)|(x.isna()&y.isna())).fillna(False)
            details[col]=dict(dtype_original=str(x.dtype),dtype_regenerated=str(y.dtype),same_dtype=same_dtype,exact_mismatches=int((~exact).sum()),outside_tolerance=int((~exact).sum()))
    return dict(status="CHARGING_B_PRIVATE_TABLE_COMPARISON",original_sha256=sha(original),regenerated_sha256=sha(regenerated),rows=len(a),columns=len(a.columns),same_row_order=True,original_parquet_writer=pq.ParquetFile(original).metadata.created_by,regenerated_parquet_writer=pq.ParquetFile(regenerated).metadata.created_by,all_columns_exact=all(d["same_dtype"] and not d["exact_mismatches"] for d in details.values()),all_columns_within_tolerance=all(d["same_dtype"] and not d["outside_tolerance"] for d in details.values()),columns_detail=details,physical_failure_validated=False)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--original",type=Path,required=True);p.add_argument("--regenerated",type=Path,required=True);p.add_argument("--output",type=Path,required=True);args=p.parse_args()
    z=compare(args.original,args.regenerated)
    with args.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False))
    if not z["all_columns_within_tolerance"]:raise SystemExit(2)
