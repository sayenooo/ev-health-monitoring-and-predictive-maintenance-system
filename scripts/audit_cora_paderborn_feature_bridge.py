"""Descriptive feature-direction bridge; no fitted model or cross-source score."""
import csv
import gzip
import hashlib
import json
import math
import statistics as st
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "components/motor/results/full_ingestion/paderborn_features.csv.gz"
F50 = ROOT / "reports/p05_cora_repeat_features_20261211.json"
OTHER = ROOT / "reports/p05_cora_speed_robustness_20261211.json"
FEATURES = {"pearson_kurtosis": "kurtosis", "crest_factor": "crest_factor"}

def direction(a, b):
    return (b > a) - (b < a)

def mean(values):
    assert values and all(math.isfinite(v) for v in values)
    return st.fmean(values)

def main():
    with gzip.open(P, "rt", newline="") as f:
        rows = list(csv.DictReader(f))
    assert 900 <= len(rows) <= 960
    assert len({r["bearing_id"] for r in rows}) == 12
    assert len({(r["bearing_id"], r["condition_id"], r["replicate"]) for r in rows}) == len(rows)
    regimes = sorted({r["condition_id"] for r in rows})
    assert len(regimes) == 4
    labels = defaultdict(set)
    for r in rows:
        labels[r["bearing_id"]].add(int(r["label"]))
    assert all(len(v) == 1 and v <= {0, 1} for v in labels.values())
    pader = {}
    for regime in regimes:
        pader[regime] = {}
        subset = [r for r in rows if r["condition_id"] == regime]
        for k, col in FEATURES.items():
            groups = defaultdict(list)
            for r in subset:
                groups[(int(r["label"]), r["bearing_id"])].append(float(r["vibration_1_" + col]))
            h = [mean(v) for (label, _), v in groups.items() if label == 0]
            d = [mean(v) for (label, _), v in groups.items() if label == 1]
            assert len(h) + len(d) == 12
            pader[regime][k] = {"healthy_bearings":len(h), "defect_bearings":len(d),
                "healthy_mean":mean(h),"defect_mean":mean(d),"direction":direction(mean(h),mean(d))}
    f50 = json.loads(F50.read_text())
    other = json.loads(OTHER.read_text())
    c = [{**r, "setpoint":50} for r in f50["signals"]] + other["signals"]
    assert len(c)==79 and len({r["file_id"] for r in c})==79 and len({r["sha256"] for r in c})==79
    assert sum(r["n"] for r in c)==8280000
    cora = {}
    for speed in (5,15,50,60):
        cora[str(speed)] = {}
        for k in FEATURES:
            h = [r["features"][k] for r in c if r["setpoint"]==speed and r["channel"]=="Vx" and r["state"]=="H"]
            d = [r["features"][k] for r in c if r["setpoint"]==speed and r["channel"]=="Vx" and r["state"]=="BD"]
            assert len(h)==len(d)==5
            cora[str(speed)][k] = {"healthy_repeats":len(h),"defect_repeats":len(d),
                "healthy_mean":mean(h),"defect_mean":mean(d),"direction":direction(mean(h),mean(d))}
    result = {"paderborn_records":len(rows),"paderborn_bearings":12,"cora_vibration_signals":40,
        "paderborn":pader,"cora":cora,"direction_counts":{k:{name:{"increase":sum(v[k]["direction"]==1 for v in s.values()),"decrease":sum(v[k]["direction"]==-1 for v in s.values()),"tie":sum(v[k]["direction"]==0 for v in s.values())} for name,s in (("Paderborn",pader),("CORA",cora))} for k in FEATURES},
        "input_sha256":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (P,F50,OTHER)},
        "scope":"descriptive retained features; no regime pairing; no model score",
        "model_trained":False,"model_scored":False,"independent_ev_validation":False,"independent_physical_units_verified":False}
    print(json.dumps(result,sort_keys=True,allow_nan=False))
if __name__=="__main__":
    main()
