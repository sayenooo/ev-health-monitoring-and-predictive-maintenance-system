"""Exploratory reuse screen control, not physical identity proof.
No QAS values or individual outcomes used to choose fingerprints.
Use known EVBattery3/NC2023 brand2 reference pairs, no labels.
"""
import argparse
from collections import defaultdict
import hashlib
import heapq
import json
from pathlib import Path
import tarfile
import numpy as np
import screen_evbattery_rounded_tolerance as base
from recheck_evbattery_suspect_pairs import REFERENCE

SAMPLE=128
FRAMES=8
STRIDE=3  # NC2023 source 10s; assumed QAS frame interval 30s, not a measured clock
SCALES={"fine":np.array([10.,10.,1000.,1000.]),"coarse":np.array([1.,1.,100.,100.])}

def samples(path):
    base.verify(path,base.PINS[path.name])
    heaps=defaultdict(list);n=0
    with tarfile.open(path,"r|gz") as t:
        for m in t:
            if not base.is_snippet_member(m):continue
            if m.size>1024**2:raise ValueError("member budget")
            a,meta=base.load(t.extractfile(m).read());n+=1
            car=int(meta["car"])
            a=np.asarray(a,dtype=np.float64)
            if a.shape!=(128,8) or not np.isfinite(a).all():raise ValueError("invalid snippet")
            rank=int.from_bytes(hashlib.sha256(m.name.encode()).digest()[:8],"big")
            h=heaps[car]
            if len(h)<SAMPLE or rank < -h[0][0]:
                item=(-rank,n,a[:,1:5].copy())
                if len(h)<SAMPLE:heapq.heappush(h,item)
                else:heapq.heapreplace(h,item)
    if (len(heaps),n)!=base.COUNTS[path.name]:raise ValueError("inventory mismatch")
    return {k:[a for _,_,a in h] for k,h in heaps.items()},n

def keys(a,scale,stride=STRIDE):
    """Only native current, percent SOC, measured voltage extrema.
    Exclude flat/idle windows; all start offsets, no timestamp alignment assumed."""
    if a.ndim!=2 or a.shape[1]!=4 or not np.isfinite(a).all():raise ValueError("bad common channels")
    for i in range(len(a)-(FRAMES-1)*stride):
        x=a[i:i+FRAMES*stride:stride]
        if len(x)!=FRAMES:continue
        if (x[:,0]>-1).any() or np.ptp(x[:,1])<1 or (x[:,2]<x[:,3]).any():continue
        if (x[:,2:4]<2).any() or (x[:,2:4]>4.5).any():continue
        yield hashlib.sha256(np.rint(x*scale).astype("<i4").tobytes()).digest()[:16]

def fingerprints(arrays,scale):
    return {h for a in arrays for h in keys(a,scale)}

def run(directory):
    left,nl=samples(directory/base.CONTROL)
    right,nr=samples(directory/"battery_brand2.tar.gz")
    pairs=sorted(REFERENCE)
    if set(left)!={a for a,b in pairs} or set(right)!={b for a,b in pairs}:raise ValueError("reference inventory mismatch")
    metrics={}
    for name,scale in SCALES.items():
        a={k:fingerprints(v,scale) for k,v in left.items()}
        b={k:fingerprints(v,scale) for k,v in right.items()}
        pos=[len(a[x]&b[y]) for x,y in pairs]
        neg=[len(a[x]&b[pairs[(i+1)%len(pairs)][1]]) for i,(x,y) in enumerate(pairs)]
        metrics[name]=dict(positive_pairs=len(pos),positive_pairs_any_hit=sum(v>0 for v in pos),
          positive_pairs_at_least_3_keys=sum(v>=3 for v in pos),positive_total_shared_keys=sum(pos),
          negative_reference_pairs=len(neg),negative_pairs_any_hit=sum(v>0 for v in neg),
          negative_pairs_at_least_3_keys=sum(v>=3 for v in neg),negative_total_shared_keys=sum(neg),
          left_vehicles_with_keys=sum(bool(v) for v in a.values()),right_vehicles_with_keys=sum(bool(v) for v in b.values()))
    return dict(status="REFERENCE_CONTROL_ONLY",metrics=metrics,source_snippets=[nl,nr],sample_per_vehicle=SAMPLE,
      stride=STRIDE,frames=FRAMES,control_is_public_reference_not_vin_proof=True,
      candidate_qas_accessed=False,labels_used=False,physical_independence_verified=False,model_scored=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--archives",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();z=run(a.archives)
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
