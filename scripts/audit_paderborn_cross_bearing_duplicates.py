"""Re-download authenticated Paderborn archives; compare exact retained waveform windows across assets."""
import argparse, hashlib, io, json, sys, tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.io import loadmat

ROOT=Path(__file__).resolve().parents[1]
MOTOR=ROOT/"components/motor"
sys.path.insert(0,str(MOTOR/"scripts"))
from ingest_motor_cohorts import archive_members, download_archive, digest, HIGH

def run(output):
    manifests=json.loads((MOTOR/"results/full_ingestion/paderborn_full_manifest.json").read_text())
    ref=pd.read_csv(MOTOR/"results/full_ingestion/paderborn_features.csv.gz")
    expected=dict(zip(ref.source_member,ref.member_sha256))
    fingerprints={};seen=set();receipts=[]
    with tempfile.TemporaryDirectory(prefix="motor-cross-") as tmp:
        cache=Path(tmp)
        for m in manifests:
            bearing=m["bearing_id"]
            path,_=download_archive(bearing,cache)
            if path.stat().st_size!=m["total_bytes"] or digest(path)!=m["sha256"]:raise ValueError("archive mismatch "+bearing)
            retained=0
            for name,b in archive_members(path):
                if name not in expected:continue
                if name in seen or hashlib.sha256(b).hexdigest()!=expected[name]:raise ValueError("member mismatch "+name)
                seen.add(name)
                d=loadmat(io.BytesIO(b),simplify_cells=True)
                d=next(v for k,v in d.items() if not k.startswith("_"))
                channels={y["Name"]:y for y in d["Y"]}
                h=hashlib.sha256()
                for ch in HIGH:
                    a=np.asarray(channels[ch]["Data"],float)
                    if a.ndim!=1 or len(a)<256000 or not np.isfinite(a).all():raise ValueError("invalid waveform")
                    h.update(np.asarray(a[:256000],dtype="<f8").tobytes())
                fingerprints.setdefault(h.hexdigest(),[]).append(dict(bearing=bearing,member=name))
                retained+=1
            if retained!=m["records"]:raise ValueError("retained count mismatch "+bearing)
            receipts.append(dict(bearing=bearing,archive_sha256=m["sha256"],retained=retained))
            print(bearing,retained,flush=True)
            path.unlink()
            (cache/(bearing+".download.json")).unlink(missing_ok=True)
    if seen!=set(expected) or len(seen)!=952:raise ValueError("incomplete historical cohort")
    groups=[dict(sha256=k,records=v) for k,v in fingerprints.items() if len(v)>1]
    cross=[x for x in groups if len({r["bearing"] for r in x["records"]})>1]
    z=dict(status="PADERBORN_CROSS_BEARING_EXACT_WAVEFORM_AUDIT",retained_records=len(seen),physical_bearings=len(receipts),all_duplicate_groups=groups,cross_bearing_duplicate_groups=cross,unique_waveform_fingerprints=len(fingerprints),receipts=receipts,approximate_duplicates_checked=False,field_validated=False,models_retrained=False,scientific_acceptance=False)
    with output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
