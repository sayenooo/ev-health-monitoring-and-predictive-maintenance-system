"""Predeclared CORA F50 transient repeat feature feasibility, not model evaluation."""
import csv
import hashlib
import io
import json
import math
import statistics
from audit_cora_motor_source import ROOT, DOI, fetch

# Exactly the publisher files located in the previous audit. No substitutions.
FILES = {
    ("BD", "C1"): (534350, 534351, 534352, 534353, 534354),
    ("BD", "Vx"): (534373, 534374, 534375, 534376, 534377),
    ("H", "C1"): (534792, 534793, 534794, 534795, 534796),
    ("H", "Vx"): (534815, 534816, 534817, 534818, 534819),
}
N = {"C1": 120000, "Vx": 90000}
FEATURES = ("centered_rms", "pearson_kurtosis", "crest_factor")

def features(values):
    if not values or not all(math.isfinite(v) for v in values):
        raise ValueError("missing/nonfinite signal")
    mean = statistics.fmean(values)
    z = [x - mean for x in values]
    m2 = statistics.fmean(x*x for x in z)
    if m2 <= 0:
        raise ValueError("constant signal")
    rms = math.sqrt(m2)
    return {"centered_rms": rms, "pearson_kurtosis": statistics.fmean((x/rms)**4 for x in z),
            "crest_factor": max(abs(x) for x in z)/rms}

def read_signal(data, n):
    rows = list(csv.reader(io.StringIO(data.decode("utf-8-sig"))))
    if len(rows) != n or any(len(row) != 1 for row in rows):
        raise ValueError("unexpected scalar signal shape")
    return [float(row[0]) for row in rows]

def summarize(rows):
    out = {}
    for channel in N:
        out[channel] = {}
        for name in FEATURES:
            healthy = [r["features"][name] for r in rows if r["state"] == "H" and r["channel"] == channel]
            damaged = [r["features"][name] for r in rows if r["state"] == "BD" and r["channel"] == channel]
            if len(healthy) != 5 or len(damaged) != 5:
                raise ValueError("incomplete repeat set")
            def describe(v):
                return {"min": min(v), "max": max(v), "mean": statistics.fmean(v),
                        "sample_sd": statistics.stdev(v), "cv": statistics.stdev(v)/statistics.fmean(v)}
            pairs = [float(y > x) + 0.5*float(y == x) for x in healthy for y in damaged]
            out[channel][name] = {"healthy": describe(healthy), "bearing_defect": describe(damaged),
                                  "damaged_to_healthy_mean_ratio": statistics.fmean(damaged)/statistics.fmean(healthy),
                                  "all_25_pair_direction_fraction": statistics.fmean(pairs),
                                  "ranges_disjoint": max(healthy)<min(damaged) or max(damaged)<min(healthy)}
    return out

def main():
    demo = features([-1, 1, -1, 1])
    assert all(abs(demo[k]-1)<1e-12 for k in FEATURES)
    assert read_signal(b"1\n2\n", 2) == [1.,2.]
    try:
        read_signal(b"1,2\n", 1)
    except ValueError:
        pass
    else:
        raise AssertionError("multi-column signal accepted")
    meta = json.loads(fetch(ROOT+"datasets/:persistentId/?persistentId=doi:"+DOI,20*1024*1024))["data"]["latestVersion"]
    if (meta["versionNumber"],meta["versionMinorNumber"]) != (3,0):
        raise ValueError("publisher version changed")
    byid = {f["dataFile"]["id"]: f for f in meta["files"]}
    rows = []
    for (state,channel), ids in FILES.items():
        for repeat,file_id in enumerate(ids,1):
            f = byid[file_id]
            x = f["dataFile"]
            expected = f"{state}_F50_T_{channel}_{repeat}.csv"
            if f.get("restricted") or x.get("originalFileName","").lower() != expected.lower():
                raise ValueError("source file identity changed")
            check = x["checksum"]
            if check["type"].upper() != "MD5":
                raise ValueError("unexpected checksum algorithm")
            data = fetch(ROOT+"access/datafile/"+str(file_id)+"?format=original",10*1024*1024)
            if hashlib.md5(data).hexdigest() != check["value"].lower():
                raise ValueError("publisher checksum mismatch")
            vals = read_signal(data,N[channel])
            rows.append({"state":state,"channel":channel,"repeat":repeat,"file_id":file_id,
                         "publisher_md5":check["value"],"sha256":hashlib.sha256(data).hexdigest(),
                         "bytes":len(data),"n":len(vals),"features":features(vals)})
            print("verified",expected,flush=True)
    if len(rows)!=20 or len({x["sha256"] for x in rows})!=20:
        raise ValueError("missing or duplicate signals")
    result = {"doi":DOI.lower(),"version":"3.0","scope":"one bench, F50 transient, repeat-level descriptive feasibility",
              "files_verified":len(rows),"finite_values":sum(x["n"] for x in rows),
              "signals":rows,"summary":summarize(rows),"time_vectors_verified":False,
              "units_cross_source_verified":False,"independent_physical_units_verified":False,
              "model_scored":False,"model_trained":False,"independent_ev_validation":False,
              "raw_payload_retained":False}
    print(json.dumps(result,sort_keys=True,allow_nan=False))

if __name__ == "__main__":
    main()
