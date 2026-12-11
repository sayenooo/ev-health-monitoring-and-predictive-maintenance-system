"""Re-extract historical PRONOSTIA feature table from a revision-pinned mirror.

Verify all six historical directory tree identities and every raw CSV blob.
No refitting, replacement of historical data or claim of publisher byte identity.
"""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
MOTOR=ROOT/"components/motor"
sys.path.insert(0,str(MOTOR/"scripts"))
from ingest_motor_cohorts import stats

REV="577c77f1d8d284e2eadc8e17fe49d58907d7ad01"
PINS={
    "Bearing1_1":("fbbd857220f76b82567fe24b22b93b97db97dfef",2803),
    "Bearing1_2":("bd51ecefd3a74510e6c3b5cec6273e9ff4a8d6c7",871),
    "Bearing2_1":("4733390ff54bf6c91d7b22fb0c84466a3dabf2e5",911),
    "Bearing2_2":("dd5ac146098a9c08897b047119851c74635084d1",797),
    "Bearing3_1":("cccf10b5fbb7c6d6b0bbf12e72140b0f8cda982b",515),
    "Bearing3_2":("2618db4e33651cab4818bf07b5c083b7d5fa65a9",1637),
}
REF_SHA="f9fc8ef4d98a8e4348e5090618ef313f5a617453feef20699f05b16e1c15b9e5"
QUARANTINE={("Bearing1_1",2121),("Bearing1_1",2122)}
ATOL=1e-10
RTOL=1e-9

def git(root,*args):
    return subprocess.check_output(["git","-C",str(root),*args],text=True).strip()

def parse(raw):
    first=raw.decode().splitlines()[0]
    sep=";" if first.count(";")>first.count(",") else ","
    a=pd.read_csv(io.BytesIO(raw),sep=sep,header=None).to_numpy(float)
    if a.shape!=(2560,6) or not np.isfinite(a).all():raise ValueError("source CSV schema")
    # The pinned Bearing3_2 source contains a rounded 1e6 microsecond
    # boundary inside a waveform. Preserve bytes; do not normalize clocks.
    # First-row clocks remain strict because they define the frozen origin.
    if not ((a[:,:4]==np.floor(a[:,:4])).all() and
            ((a[:,:3]>=0)&(a[:,:3]<np.array([24,60,60]))).all() and
            ((a[:,3]>=0)&(a[:,3]<=1000000)).all() and a[0,3]<1000000):
        raise ValueError("invalid clock fields")
    return a

def clock(a):
    return float(a[0,0]*3600+a[0,1]*60+a[0,2]+a[0,3]/1e6)

def time_flags(clocks,indices):
    elapsed=np.asarray(clocks,float)-clocks[0]
    expected=(np.asarray(indices,int)-indices[0])*10
    return elapsed,np.abs(elapsed-expected)<.01

def audit(mirror):
    if git(mirror,"rev-parse","HEAD")!=REV:raise ValueError("unexpected mirror revision")
    raw=gzip.decompress((MOTOR/"results/full_ingestion/pronostia_features.csv.gz").read_bytes())
    if hashlib.sha256(raw).hexdigest()!=REF_SHA:raise ValueError("frozen feature digest mismatch")
    ref=pd.read_csv(io.BytesIO(raw))
    if len(ref)!=7532 or ref.duplicated(["bearing_id","record_index"]).any():raise ValueError("reference keys")
    rows=[];excluded=[];receipts=[];signals=defaultdict(list);blobs=defaultdict(list)
    for bearing,(tree,n) in PINS.items():
        prefix="Learning_set/"+bearing
        if git(mirror,"rev-parse","HEAD:"+prefix)!=tree:raise ValueError("tree identity mismatch")
        items=[]
        for line in git(mirror,"ls-tree","HEAD:"+prefix).splitlines():
            meta,name=line.split("\t")
            mode,kind,blob=meta.split()
            if name.startswith("acc_") and name.endswith(".csv"):
                if kind!="blob" or mode!="100644":raise ValueError("unexpected source mode")
                items.append((int(name[4:-4]),name,blob))
        items.sort()
        if len(items)!=n or [x[0] for x in items]!=list(range(1,n+1)):raise ValueError("record sequence mismatch")
        local=[];max_abs_peak=0.;above20=0;rounded_clock_boundaries=[]
        for idx,name,blob in items:
            p=mirror/prefix/name
            if not p.is_file() or p.is_symlink() or p.stat().st_size>1024**2:raise ValueError("invalid CSV")
            b=p.read_bytes()
            if hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()!=blob:raise ValueError("Git blob mismatch")
            try:a=parse(b)
            except ValueError as e:raise ValueError(f"{bearing}/{name}: {e}") from e
            boundary_rows=np.flatnonzero(a[:,3]==1000000)
            if len(boundary_rows):rounded_clock_boundaries.append(dict(record_index=idx,source_blob_sha=blob,one_based_rows=(boundary_rows+1).tolist()))
            signals[hashlib.sha256(np.asarray(a[:,4:],dtype="<f8").tobytes()).hexdigest()].append((bearing,idx))
            blobs[blob].append((bearing,idx))
            peak=float(np.abs(a[:,4:]).max());max_abs_peak=max(max_abs_peak,peak);above20+=int(peak>20)
            row=dict(bearing_id=bearing,record_index=idx,clock_seconds=clock(a),source_file=name,source_blob_sha=blob)
            for c,ch in [(4,"horizontal"),(5,"vertical")]:
                for key,value in stats(a[:,c],25600).items():row[ch+"_"+key]=value
            local.append(row)
        elapsed,valid=time_flags([x["clock_seconds"] for x in local],[x["record_index"] for x in local])
        for row,t,ok in zip(local,elapsed,valid):
            row["elapsed_s"]=float(t)
            if ok:rows.append(row)
            else:excluded.append(row)
        receipts.append(dict(bearing=bearing,records=n,verified_blobs=n,valid_time_records=int(valid.sum()),
            max_absolute_signal_value=max_abs_peak,records_peak_over_20_in_source_units=above20,
            rounded_microsecond_boundary_records=rounded_clock_boundaries,rounded_microsecond_boundary_rows=sum(len(x["one_based_rows"]) for x in rounded_clock_boundaries)))
        print("verified",bearing,n,flush=True)
    if {(x["bearing_id"],x["record_index"]) for x in excluded}!=QUARANTINE:raise ValueError("quarantine mismatch")
    result=pd.DataFrame(rows)
    keys=["bearing_id","record_index"]
    j=ref.merge(result,on=keys,how="outer",indicator=True,suffixes=("_old","_new"),validate="one_to_one")
    if len(j)!=7532 or not j._merge.eq("both").all():raise ValueError("historical key mismatch")
    for c in ("source_file","source_blob_sha"):
        if not j[c+"_old"].eq(j[c+"_new"]).all():raise ValueError("source metadata mismatch")
    cols=[c for c in result if c.startswith(("horizontal_","vertical_"))]+["clock_seconds","elapsed_s"]
    errors={}
    for c in cols:
        a=j[c+"_old"].to_numpy(float);b=j[c+"_new"].to_numpy(float)
        if not np.isfinite(a).all() or not np.isfinite(b).all():raise ValueError("nonfinite feature")
        errors[c]=dict(max_abs_error=float(np.max(np.abs(a-b))),matching_rows=int(np.isclose(a,b,atol=ATOL,rtol=RTOL).sum()))
    def duplicate_groups(mapping):
        return [dict(count=len(v),records=[list(x) for x in v]) for v in mapping.values() if len(v)>1]
    return dict(status="PRONOSTIA_MIRROR_FEATURE_PARITY_AUDIT",mirror_revision=REV,reference_sha256=REF_SHA,
        total_verified_csv=sum(v["verified_blobs"] for v in receipts),raw_sample_rows=7534*2560,retained_rows=len(result),
        quarantined=[{k:x[k] for k in ("bearing_id","record_index","clock_seconds","source_blob_sha")} for x in excluded],
        feature_tolerances=dict(atol=ATOL,rtol=RTOL),features=errors,
        all_features_match=all(v["matching_rows"]==7532 for v in errors.values()),
        exact_raw_blob_duplicate_groups=duplicate_groups(blobs),
        exact_two_channel_signal_duplicate_groups=duplicate_groups(signals),
        bearings=receipts,source_units_independently_verified=False,publisher_byte_identity_verified=False,
        physical_endpoint_verified=False,model_retrained=False,scientific_acceptance=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mirror",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    z=audit(a.mirror)
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
