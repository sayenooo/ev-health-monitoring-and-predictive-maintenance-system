"""Read-only Paderborn raw parity, no training or EV transfer claim."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import numpy as np
import pandas as pd
from scipy.io import loadmat

ROOT=Path(__file__).resolve().parents[1]
MOTOR=ROOT/"components/motor"
sys.path.insert(0,str(MOTOR/"scripts"))
from ingest_motor_cohorts import archive_members, download_archive, digest, stats, HIGH

ATOL=1e-10
RTOL=1e-9
BASE=MOTOR/"results/full_ingestion"

def audit(bearing,cache):
    manifests=json.loads((BASE/"paderborn_full_manifest.json").read_text())
    m=next(x for x in manifests if x["bearing_id"]==bearing)
    cache.mkdir(parents=True,exist_ok=True)
    archive,receipt=download_archive(bearing,cache)
    if archive.stat().st_size!=m["total_bytes"] or digest(archive)!=m["sha256"]:
        raise ValueError("historical archive identity mismatch")
    ref=pd.read_csv(BASE/"paderborn_features.csv.gz")
    ref=ref[ref.bearing_id==bearing].copy()
    if len(ref)!=m["records"] or ref.source_member.duplicated().any():
        raise ValueError("historical reference keys")
    old_members={x["source_member"]:x for x in m.get("all_members",[])}
    old_excluded={x["source_member"] for x in m.get("excluded",[])}
    rows=[]; excluded=[]; members=[]; seen=set(); waveform_hashes={}
    for name,b in archive_members(archive):
        match=re.fullmatch(r"(N\d+_M\d+_F\d+)_(K[AIB]?\d+)_(\d+)",Path(name).stem)
        if not match or match[2]!=bearing or name in seen:raise ValueError("unexpected member "+name)
        seen.add(name)
        member_sha=hashlib.sha256(b).hexdigest()
        d=loadmat(io.BytesIO(b),simplify_cells=True)
        d=next(v for k,v in d.items() if not k.startswith("_"))
        channels={y["Name"]:y for y in d["Y"]}
        arrays={}
        for ch in HIGH:
            y=channels[ch]
            a=np.asarray(y["Data"],float)
            t=np.asarray(d["X"][int(y["XIndex"])-1]["Data"],float)
            if a.ndim!=1 or t.ndim!=1 or len(a)!=len(t) or not np.isfinite(a).all() or not np.isfinite(t).all() or not (np.diff(t)>0).all():
                raise ValueError("signal/time audit failed "+name+" "+ch)
            arrays[ch]=a
        lengths={ch:len(a) for ch,a in arrays.items()}
        members.append(dict(source_member=name,member_sha256=member_sha,samples=lengths))
        if old_members and (name not in old_members or old_members[name]["member_sha256"]!=member_sha or old_members[name]["samples"]!=lengths):
            raise ValueError("historical member provenance mismatch "+name)
        if min(lengths.values())<256000:
            excluded.append(dict(source_member=name,samples=lengths));continue
        h=hashlib.sha256()
        row=dict(source_member=name,member_sha256=member_sha,condition_id=match[1],replicate=int(match[3]))
        for ch,a in arrays.items():
            h.update(np.asarray(a[:256000],dtype="<f8").tobytes())
            for key,value in stats(a[:256000],64000).items():row[ch+"_"+key]=value
        waveform_hashes.setdefault(h.hexdigest(),[]).append(name)
        rows.append(row)
    if len(members)!=80 or len(rows)!=len(ref) or {x["source_member"] for x in excluded}!=old_excluded:
        raise ValueError("historical record/exclusion mismatch")
    if old_members and seen!=set(old_members):raise ValueError("historical member inventory mismatch")
    result=pd.DataFrame(rows)
    j=ref.merge(result,on="source_member",how="outer",indicator=True,suffixes=("_old","_new"),validate="one_to_one")
    if not j._merge.eq("both").all():raise ValueError("historical member keys mismatch")
    for c in ("member_sha256","condition_id","replicate"):
        if not j[c+"_old"].eq(j[c+"_new"]).all():raise ValueError("historical metadata mismatch "+c)
    errors={}
    for c in result:
        if not c.startswith(tuple(ch+"_" for ch in HIGH)):continue
        a=j[c+"_old"].to_numpy(float);b=j[c+"_new"].to_numpy(float)
        if not np.isfinite(a).all() or not np.isfinite(b).all():raise ValueError("nonfinite feature "+c)
        errors[c]=dict(max_abs_error=float(np.max(np.abs(a-b))),matching_rows=int(np.isclose(a,b,atol=ATOL,rtol=RTOL).sum()))
    if len(errors)!=18:raise ValueError("unexpected feature count")
    return dict(status="PADERBORN_RAW_FEATURE_PARITY",bearing=bearing,archive_sha256=m["sha256"],archive_bytes=m["total_bytes"],archive_identity_matches=True,source_records=len(members),retained_rows=len(rows),excluded=excluded,complete_historical_member_manifest=bool(old_members),members=members,feature_tolerances=dict(atol=ATOL,rtol=RTOL),features=errors,all_features_match=all(v["matching_rows"]==len(ref) for v in errors.values()),exact_retained_window_duplicate_groups=[v for v in waveform_hashes.values() if len(v)>1],physical_ev_transfer_verified=False,model_retrained=False,scientific_acceptance=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bearing",required=True)
    p.add_argument("--cache",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    result=audit(a.bearing,a.cache)
    with a.output.open("x") as f:json.dump(result,f,indent=2,allow_nan=False)
    print(json.dumps({k:v for k,v in result.items() if k!="members"},indent=2,allow_nan=False),flush=True)
    if not result["all_features_match"]:sys.exit(2)
