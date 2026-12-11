"""Compare NASA publisher MAT discharge capacity against the historical CSV.

Read selected files from bounded nested ZIPs without extracting archive paths.
Record observed hashes; first acquisition is not a previously pinned checksum.
No training, future capacity smoothing, cycle dropping or replacement of history.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import zipfile
import numpy as np
import pandas as pd
from scipy.io import loadmat

CELLS={"B0005":168,"B0006":168,"B0007":168,"B0018":132}
ROOT=Path(__file__).resolve().parents[1]
REFERENCE=ROOT/"components/battery/data/processed/nasa_capacity.csv"
REFERENCE_SHA="7edccd38f1f471fa2f6aaddab52b56c907efef0030728448b7641617d5ed9a92"
REFERENCE_BLOB="adbecc26dd2b695e14d1f705d69e01b83c205395"
ROOT_REFERENCE_BLOB="471d5692ed0117ecdea2ae39a65afc039520f10f"
MAX_MEMBER=512*1024**2
MAX_NESTED_TOTAL=2*1024**3

def sha_file(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(4*1024**2),b""):h.update(chunk)
    return h.hexdigest()

def mat_files(path):
    found={}
    budget=0
    def scan(z,depth):
        nonlocal budget
        if depth>2:raise ValueError("unexpected archive nesting")
        for member in z.infolist():
            if member.is_dir():continue
            name=PurePosixPath(member.filename).name
            stem=PurePosixPath(name).stem.upper()
            if name.lower().endswith(".mat") and stem in CELLS:
                if stem in found:raise ValueError("duplicate selected MAT")
                if member.file_size>MAX_MEMBER:raise ValueError("MAT exceeds bound")
                budget+=member.file_size
                if budget>MAX_NESTED_TOTAL:raise ValueError("archive budget exceeded")
                found[stem]=z.read(member)
            elif name.lower().endswith(".zip"):
                if member.file_size>MAX_MEMBER:raise ValueError("nested ZIP exceeds bound")
                budget+=member.file_size
                if budget>MAX_NESTED_TOTAL:raise ValueError("archive budget exceeded")
                with zipfile.ZipFile(io.BytesIO(z.read(member))) as inner:scan(inner,depth+1)
    with zipfile.ZipFile(path) as z:scan(z,0)
    if set(found)!=set(CELLS):raise ValueError("missing selected MAT files: "+str(sorted(set(CELLS)-set(found))))
    return found

def extract(cell,raw):
    mat=loadmat(io.BytesIO(raw),simplify_cells=True,verify_compressed_data_integrity=True)
    obj=mat[cell]
    cycles=np.atleast_1d(obj["cycle"])
    capacities=[]
    types={}
    for cycle in cycles:
        kind=str(cycle["type"]).strip()
        types[kind]=types.get(kind,0)+1
        if kind!="discharge":continue
        cap=np.asarray(cycle["data"]["Capacity"],dtype=float)
        if cap.size!=1 or not np.isfinite(cap).all() or cap.item()<=0:
            raise ValueError("invalid publisher capacity")
        capacities.append(cap.item())
    if not capacities:raise ValueError("no discharge records")
    return np.asarray(capacities),types

def compare(cell,values,ref):
    old=ref[ref.battery_id==cell].sort_values("discharge_index")
    if len(old)!=CELLS[cell] or not np.array_equal(old.discharge_index,np.arange(1,len(old)+1)):
        raise ValueError("reference inventory changed")
    same=len(values)==len(old)
    d=np.abs(values-old.capacity_ah.to_numpy()) if same else None
    return dict(cell=cell,primary_discharges=len(values),historical_discharges=len(old),
        same_count=same,exact_at_six_decimal_precision=bool(same and np.array_equal(np.round(values,6),old.capacity_ah.to_numpy())),
        max_abs_difference_ah=float(d.max()) if same else None,
        rows_within_half_micro_ah=int((d<=.500001e-6).sum()) if same else None,
        first_primary_capacity_ah=float(values[0]),last_primary_capacity_ah=float(values[-1]))

def audit(path,reference=REFERENCE,*,origin='publisher_download'):
    if origin not in ('publisher_download','revision_pinned_mirror'):
        raise ValueError('unknown source origin')
    component_bytes=reference.read_bytes()
    root_bytes=(ROOT/"data/processed/nasa_capacity.csv").read_bytes()
    def git_blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if git_blob(component_bytes)!=REFERENCE_BLOB or git_blob(root_bytes)!=ROOT_REFERENCE_BLOB:
        raise ValueError("historical reference Git blob changed")
    if component_bytes.replace(b"\r\n",b"\n")!=root_bytes.replace(b"\r\n",b"\n"):
        raise ValueError("historical reference logical contents differ")
    ref=pd.read_csv(reference)
    if set(ref.battery_id)!=set(CELLS) or len(ref)!=sum(CELLS.values()):raise ValueError("reference inventory changed")
    if not np.isfinite(ref.capacity_ah).all() or (ref.capacity_ah<=0).any():raise ValueError("invalid reference")
    rows=[]
    for cell,raw in sorted(mat_files(path).items()):
        values,types=extract(cell,raw)
        rows.append(dict(**compare(cell,values,ref),mat_sha256=hashlib.sha256(raw).hexdigest(),
                         mat_bytes=len(raw),operation_counts=types))
    return dict(status="NASA_PRIMARY_CAPACITY_PARITY_AUDIT",archive_sha256=sha_file(path),archive_bytes=path.stat().st_size,
                historical_csv_sha256=sha_file(reference),historical_root_csv_sha256=hashlib.sha256(root_bytes).hexdigest(),
                historical_passport_sha256=REFERENCE_SHA,historical_passport_matches_root=hashlib.sha256(root_bytes).hexdigest()==REFERENCE_SHA,
                historical_reference_git_blobs_verified=True,historical_logical_contents_equal=True,source_hash_previously_pinned=False,
                source_origin=origin,publisher_archive_identity_verified=False,
                all_cells_match_at_historical_precision=all(r["exact_at_six_decimal_precision"] for r in rows),
                cells=rows,model_retrained=False,field_pack_validation=False,scientific_acceptance=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--origin",choices=["publisher_download","revision_pinned_mirror"],default="publisher_download")
    a=p.parse_args()
    if a.output.exists():raise ValueError("fresh output required")
    report=audit(a.archive,origin=a.origin)
    with a.output.open("x") as f:json.dump(report,f,indent=2,allow_nan=False)
    print(json.dumps(report,indent=2,allow_nan=False),flush=True)
