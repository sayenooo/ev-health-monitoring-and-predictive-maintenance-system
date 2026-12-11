"""Targeted recheck of prior suspect pairs, with curator reference identity control.

All four source archives SHA-pinned. No outcomes, IDs, raw arrays or fingerprints
published. Reference mapping is public curator evidence, not VIN adjudication.
Higher-budget recheck is exploratory, not an independent confirmatory test.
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

# Public reference (NC2023 -> EVBattery), pinned curator Git blob 2d4e875794d2dbf3e5f261ac69968b11fcbfb918
# https://github.com/Astrolabe-Analytics/public-battery-field-data/blob/0c17dfc1526c1cc8832127b17b0a60ac4cc41f2a/reports/facts/_cache/zhang2023_evbattery_pairs.json
REFERENCE = {
    "201": 535,
    "202": 517,
    "203": 543,
    "204": 501,
    "205": 521,
    "206": 507,
    "207": 516,
    "208": 511,
    "209": 520,
    "210": 515,
    "211": 527,
    "212": 502,
    "213": 503,
    "214": 512,
    "215": 504,
    "216": 538,
    "217": 536,
    "218": 508,
    "219": 518,
    "220": 513,
    "221": 519,
    "222": 528,
    "223": 530,
    "224": 540,
    "225": 534,
    "226": 531,
    "227": 522,
    "228": 544,
    "229": 549,
    "231": 548,
    "232": 547,
    "233": 509,
    "234": 523,
    "235": 505,
    "236": 532,
    "237": 500,
    "238": 526,
    "239": 541,
    "240": 533,
    "241": 510,
    "242": 525,
    "243": 514,
    "244": 537,
    "245": 524,
    "246": 506,
    "247": 539,
    "248": 542,
    "249": 529,
    "250": 546
}
REFERENCE = {(e, int(z)) for z, e in REFERENCE.items()}
SAMPLE = 512
ARCHIVES = ("battery_dataset1.tar.gz", "battery_brand1.tar.gz", base.CONTROL, "battery_brand2.tar.gz")

def strong_pairs(a,b):
    rv=base.rounded_votes(a,b)
    tv,_,_=base.tolerance_votes(a,b)
    return base.mutual_strong(rv,base.MIN_VOTES)|base.mutual_strong(tv,3)

def larger_samples(path, ids):
    base.verify(path,base.PINS[path.name])
    heaps=defaultdict(list)
    count=0
    cars=set()
    with tarfile.open(path,"r|gz") as archive:
        for m in archive:
            if not base.is_snippet_member(m):
                continue
            if m.size>1024*1024:
                raise ValueError("unexpected member size")
            a,meta=base.load(archive.extractfile(m).read())
            count+=1
            car=int(meta["car"])
            cars.add(car)
            if car not in ids:
                continue
            a=np.asarray(a,dtype=np.float64)
            if a.shape!=(128,8) or not np.isfinite(a).all():
                raise ValueError("invalid snippet")
            rank=int.from_bytes(hashlib.sha256(m.name.encode()).digest()[:8],"big")
            h=heaps[car]
            if len(h)<SAMPLE or rank < -h[0][0]:
                item=(-rank,count,str(meta["charge_segment"]),a[:,1:7].astype(np.float32))
                if len(h)<SAMPLE:
                    heapq.heappush(h,item)
                else:
                    heapq.heapreplace(h,item)
    if (len(cars),count)!=base.COUNTS[path.name] or set(heaps)!=set(ids):
        raise ValueError("incomplete targeted inventory")
    return {car:[(seg,a) for _,_,seg,a in h] for car,h in heaps.items()}

def pair_evidence(left,right):
    buckets=defaultdict(list)
    for seg,a in right:
        buckets[seg].append(a)
    sessions=set()
    hits=comparisons=0
    for seg,a in left:
        for b in buckets.get(seg,()):
            if abs(float(a[64,1])-float(b[64,1]))>11:
                continue
            comparisons+=1
            if base.tolerance(a,b):
                hits+=1
                sessions.add(seg)
                break
    return dict(left_windows=len(left),right_windows=len(right),matched_left_windows=hits,
                matched_distinct_sessions=len(sessions),comparisons=comparisons,
                at_least_three_sessions=len(sessions)>=3)

def aggregate(rows):
    counts=[x["matched_distinct_sessions"] for x in rows]
    return dict(pairs=len(rows),pairs_with_any_session=sum(n>0 for n in counts),
                pairs_with_at_least_three_sessions=sum(n>=3 for n in counts),
                matched_session_count_histogram={str(n):counts.count(n) for n in sorted(set(counts))},
                compared_windows=sum(x["comparisons"] for x in rows))

def reference_account(found,reference):
    return dict(found_pairs=len(found),reference_pairs=len(reference),
                correctly_recovered_pairs=len(found&reference),
                nonreference_pairs=len(found-reference),missed_reference_pairs=len(reference-found))

def run(directory):
    # First reproduce previous 128-window discovery using the unchanged algorithm.
    if base.SAMPLE_PER_EV!=128:
        raise ValueError("original discovery budget changed")
    a,b,c,d=ARCHIVES
    data={name:base.scan(directory/name) for name in ARCHIVES}
    suspects=strong_pairs(data[a],data[b])
    known=strong_pairs(data[c],data[d])
    if len(suspects)!=14 or len(known)!=47:
        raise ValueError(f"prior discovery not reproduced: suspects={len(suspects)}, control={len(known)}")
    control=reference_account(known,REFERENCE)
    del data
    # Keep candidate identities local to runner, never print.
    left=larger_samples(directory/a,{x for x,y in suspects})
    right=larger_samples(directory/b,{y for x,y in suspects})
    candidate=aggregate([pair_evidence(left[x],right[y]) for x,y in sorted(suspects)])
    del left,right
    left=larger_samples(directory/c,{x for x,y in REFERENCE})
    right=larger_samples(directory/d,{y for x,y in REFERENCE})
    ordered=sorted(REFERENCE)
    positives=aggregate([pair_evidence(left[x],right[y]) for x,y in ordered])
    # Cyclic derangement across distinct externally mapped pairs; comparison
    # is a negative reference control, not independently verified VIN truth.
    negatives=aggregate([pair_evidence(left[x],right[ordered[(i+1)%len(ordered)][1]]) for i,(x,y) in enumerate(ordered)])
    return dict(status="TARGETED_RECHECK_ONLY",discovery_control=control,
                candidate_suspect_evidence=candidate,positive_reference_control=positives,
                negative_reference_control=negatives,sample_budget_per_vehicle=SAMPLE,
                minimum_matched_distinct_sessions=3,reference_is_curator_mapping_not_vin_proof=True,
                physical_independence_verified=False,scientific_acceptance=False,label_values_used=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archives",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if a.output.exists():
        raise ValueError("fresh output required")
    report=run(a.archives)
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(report,f,indent=2,allow_nan=False)
        f.write("\n")
    print(json.dumps(report,indent=2,allow_nan=False),flush=True)
