"""Exploratory reference-only sensitivity check; no QAS data or labels used."""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from probe_qas_overlap_reference_controls import samples,base,REFERENCE,FRAMES,STRIDE

# Fixed exploratory bounds in A, percentage points, V, V. No candidate tuning.
TOLERANCES={"narrow":np.array([0.5,0.6,0.003,0.003]),
            "wide":np.array([2.0,1.0,0.010,0.010])}
START_STEP=7

def vectors(arrays):
    rows=[]
    for a in arrays:
        for i in range(0,len(a)-(FRAMES-1)*STRIDE,START_STEP):
            x=a[i:i+FRAMES*STRIDE:STRIDE]
            if len(x)!=FRAMES or not np.isfinite(x).all():continue
            if (x[:,0]>-1).any() or np.ptp(x[:,1])<1 or (x[:,2]<x[:,3]).any():continue
            if (x[:,2:4]<2).any() or (x[:,2:4]>4.5).any():continue
            rows.append(x.reshape(-1))
    return np.asarray(rows,dtype=np.float64).reshape(-1,FRAMES*4)

def pair_evidence(a,tree,scale):
    if tree is None or not len(a):return 0
    # Nearest L-infinity distance on every frame/channel; no bin-edge effect.
    d,_=tree.query(a/scale,k=1,p=np.inf,eps=0,workers=1,distance_upper_bound=1.000000001)
    return int(np.isfinite(d).sum())

def run(directory):
    l,nl=samples(directory/base.CONTROL);r,nr=samples(directory/"battery_brand2.tar.gz")
    pairs=sorted(REFERENCE)
    if set(l)!={x for x,y in pairs} or set(r)!={y for x,y in pairs}:raise ValueError("reference inventory")
    a={x:vectors(v) for x,v in l.items()};b={x:vectors(v) for x,v in r.items()}
    metrics={}
    for name,tol in TOLERANCES.items():
        scale=np.tile(tol,FRAMES)
        trees={y:cKDTree(v/scale) if len(v) else None for y,v in b.items()}
        pos=[pair_evidence(a[x],trees[y],scale) for x,y in pairs]
        neg=[pair_evidence(a[x],trees[pairs[(i+1)%len(pairs)][1]],scale) for i,(x,y) in enumerate(pairs)]
        metrics[name]=dict(tolerances=tol.tolist(),positive_pairs=len(pos),positive_any=sum(v>0 for v in pos),
            positive_at_least_3=sum(v>=3 for v in pos),negative_pairs=len(neg),negative_any=sum(v>0 for v in neg),
            negative_at_least_3=sum(v>=3 for v in neg),positive_matched_windows=sum(pos),negative_matched_windows=sum(neg))
    return dict(status="TOLERANT_REFERENCE_CONTROL_ONLY",metrics=metrics,source_snippets=[nl,nr],
        left_windows=sum(len(v) for v in a.values()),right_windows=sum(len(v) for v in b.values()),
        start_step=START_STEP,stride=STRIDE,frames=FRAMES,
        repeated_windows_not_independent=True,reference_mapping_not_vin_proof=True,
        candidate_qas_accessed=False,labels_used=False,physical_independence_verified=False,model_scored=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--archives",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();z=run(a.archives)
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
