"""Rounded full-window and bounded shifted/tolerance screen, never physical identity proof.

Source: Astrolabe-Analytics/public-battery-field-data scripts/facts/_overlap_scan.py
for channel selection, rounding and storage-resolution tolerances. This is a
distinct implementation with bounded samples; no reproduction claim.
All six SHA-pinned publisher archives are scanned; only aggregate outputs.
"""
import argparse
import collections
import hashlib
import heapq
import json
from pathlib import Path
import tarfile
import numpy as np
from screen_evbattery_nc2023_overlap import CANDIDATES, EXPOSED, verify, is_snippet_member, load

CONTROL = "battery_dataset3.tar.gz"
PINS = {**CANDIDATES, **EXPOSED, CONTROL: (177847087, "0b258606d79d6392c0f8c76e74b1f544650ab7fbf29e758f078c2c6ab74630ad")}
COUNTS = {
    "battery_dataset1.tar.gz": (217, 629121), "battery_dataset2.tar.gz": (198, 472829),
    CONTROL: (49, 176327), "battery_brand1.tar.gz": (198, 476739),
    "battery_brand2.tar.gz": (49, 194245), "battery_brand3.tar.gz": (100, 29598),
}
# All full-window signatures; deterministic bounded tolerance samples.
FAMILIES = ((slice(1, 7), 100), (slice(3, 5), 1000), (slice(1, 3), 10))
SAMPLE_PER_EV = 128
SHIFTS = (-16, -8, 0, 8, 16)
MIN_LENGTH = 112
MIN_VOTES = 10

def rounded_keys(a):
    if a.shape != (128, 8) or not np.isfinite(a).all():
        raise ValueError("invalid snippet")
    for i, (cols, scale) in enumerate(FAMILIES):
        q = np.rint(a[:, cols] * scale)
        if np.max(np.abs(q)) >= 2**31:
            raise ValueError("quantization overflow")
        yield bytes([i]) + hashlib.sha256(q.astype("<i4").tobytes()).digest()[:16]

def add_owner(index, key, car):
    old = index.get(key)
    if old is None:
        index[key] = car
    elif old != car:
        index[key] = -1

def scan(path):
    verify(path, PINS[path.name])
    index, heaps = {}, collections.defaultdict(list)
    cars = set()
    n = 0
    with tarfile.open(path, "r|gz") as t:
        for m in t:
            if not is_snippet_member(m):
                continue
            if m.size > 1024 * 1024:
                raise ValueError("unexpected member size")
            a, meta = load(t.extractfile(m).read())
            a = np.asarray(a, dtype=np.float64)
            car = int(meta["car"])
            if car < 0:
                raise ValueError("negative car identifier")
            seg = str(meta["charge_segment"])
            cars.add(car)
            n += 1
            for key in rounded_keys(a):
                add_owner(index, key, car)
            # Fixed label-blind smallest hashes of member names per vehicle.
            rank = int.from_bytes(hashlib.sha256(m.name.encode()).digest()[:8], "big")
            heap = heaps[car]
            if len(heap) < SAMPLE_PER_EV or rank < -heap[0][0]:
                item = (-rank, n, seg, a[:, 1:7].astype(np.float32))
                if len(heap) < SAMPLE_PER_EV:
                    heapq.heappush(heap, item)
                else:
                    heapq.heapreplace(heap, item)
    if (len(cars), n) != COUNTS[path.name]:
        raise ValueError(f"inventory mismatch {path.name}: {len(cars)} / {n}")
    samples = [(car, seg, a) for car, heap in heaps.items() for _, _, seg, a in heap]
    return dict(index=index, samples=samples, cars=len(cars), snippets=n)

def rounded_votes(left, right):
    # Ambiguous signatures across vehicles cannot vote. One unique key = one vote.
    votes = collections.Counter()
    a, b = left["index"], right["index"]
    if len(a) > len(b):
        for key, owner in b.items():
            partner = a.get(key, -1)
            if owner >= 0 and partner >= 0:
                votes[(partner, owner)] += 1
    else:
        for key, owner in a.items():
            partner = b.get(key, -1)
            if owner >= 0 and partner >= 0:
                votes[(owner, partner)] += 1
    return votes

def tolerance(a, b):
    # Same tolerances as curator; use only aligned overlap, not timestamp.
    for shift in SHIFTS:
        if shift >= 0:
            x, y = a[shift:], b[:128-shift]
        else:
            x, y = a[:128+shift], b[-shift:]
        if len(x) < MIN_LENGTH:
            continue
        d = np.abs(x-y)
        if (np.max(d[:,1]) < .6 and np.max(d[:,4:6]) <= 1
            and np.median(d[:,0]) < .5 and np.median(d[:,2]) < .003
            and np.median(d[:,3]) < .003):
            return True
    return False

def tolerance_votes(left, right):
    # Bounded, deliberately non-exhaustive: same released session and compatible
    # central SOC; no inference from a missing match. At most 128 windows/EV.
    buckets = collections.defaultdict(list)
    for car, seg, a in right["samples"]:
        buckets[(seg, int(np.floor(float(a[64,1]))))].append((car, a))
    votes = collections.defaultdict(set)
    comparisons = 0
    # Bound work across large common buckets; count skipped candidates explicitly.
    skipped = 0
    for car, seg, a in left["samples"]:
        soc = int(np.floor(float(a[64,1])))
        seen_partners = set()
        options = []
        for k in range(soc-10, soc+11):
            options.extend(buckets.get((seg,k), ()))
        # Deterministic input scan order, limited to 256 candidates per sample.
        skipped += max(0, len(options)-256)
        for other, bb in options[:256]:
            comparisons += 1
            if other not in seen_partners and tolerance(a, bb):
                votes[(car, other)].add(seg)
                seen_partners.add(other)
    return {pair: len(sessions) for pair, sessions in votes.items()}, comparisons, skipped

def mutual_strong(votes, minimum):
    rows, cols = collections.defaultdict(list), collections.defaultdict(list)
    for (a,b), n in votes.items():
        rows[a].append((n,b)); cols[b].append((n,a))
    def best(items):
        items = sorted(items, reverse=True)
        n, p = items[0]
        rival = items[1][0] if len(items)>1 else 0
        return p if n >= minimum and n >= 3*max(1,rival) else None
    return {(a,b) for a, choices in rows.items() if (b:=best(choices)) is not None and best(cols[b])==a}

def compare(left, right):
    rv = rounded_votes(left,right)
    tv, tested, skipped = tolerance_votes(left,right)
    rs, ts = mutual_strong(rv, MIN_VOTES), mutual_strong(tv, 3)
    combined = rs | ts
    return dict(rounded_pairs_with_votes=len(rv), rounded_unique_signature_votes=sum(rv.values()),
                rounded_mutual_strong_pairs=len(rs), tolerance_pairs_with_session_votes=len(tv),
                tolerance_mutual_strong_pairs=len(ts), combined_mutual_strong_pairs=len(combined),
                combined_left_ids=len({a for a,b in combined}), combined_right_ids=len({b for a,b in combined}),
                left_samples=len(left["samples"]), right_samples=len(right["samples"]),
                tolerance_comparisons=tested, tolerance_candidates_skipped_by_cap=skipped)

def run(directory):
    data={}
    for name in PINS:
        data[name]=scan(directory/name)
        print("scanned",name,data[name]["snippets"],flush=True)
    cases=[(CONTROL,"battery_brand2.tar.gz","known_overlap_control")]
    cases += [(a,b,"candidate_vs_development") for a in CANDIDATES for b in EXPOSED]
    cases += [("battery_dataset1.tar.gz","battery_dataset2.tar.gz","candidate_vs_candidate")]
    results=[]
    for a,b,role in cases:
        result=dict(left=a,right=b,role=role,**compare(data[a],data[b]))
        results.append(result)
        print(json.dumps(result),flush=True)
    control=results[0]
    return dict(status="BOUNDED_ROUNDED_TOLERANCE_SCREEN_ONLY",
                inventory={name:dict(released_ids=v["cars"],snippets=v["snippets"]) for name,v in data.items()},
                comparisons=results, known_overlap_control_expected=49,
                control_left_count_recovered=control["combined_left_ids"],
                control_right_count_recovered=control["combined_right_ids"],
                control_full_count_recovered=(control["combined_left_ids"]==control["combined_right_ids"]==49 and control["combined_mutual_strong_pairs"]==49),
                control_reference_pair_identity_verified=False,
                tolerance_exhaustive=False, label_values_used=False,
                physical_independence_verified=False, scientific_acceptance=False)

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
