"""CORA speed-setpoint robustness: prespecified descriptive repeat comparisons."""
import hashlib
import json
import re
import statistics
from concurrent.futures import ThreadPoolExecutor
from audit_cora_motor_source import ROOT, DOI, fetch
from audit_cora_motor_repeat_features import N, FEATURES, features, read_signal, summarize

# Direction of the previously observed F50 mean shift, frozen from run 48803689630.
F50_DIRECTION = {
    "Vx": {"centered_rms": -1, "pearson_kurtosis": 1, "crest_factor": 1},
    "C1": {"centered_rms": -1, "pearson_kurtosis": 1, "crest_factor": 1},
}
PATTERN = re.compile(r"(H|BD)_F(\d+)_T_(C1|Vx)_([1-5])\.(?:csv|tab)", re.I)

def plan(files):
    selected = {}
    for f in files:
        x = f["dataFile"]
        keys = set()
        for name in {x.get("originalFileName") or "", x.get("filename") or ""}:
            m = PATTERN.fullmatch(name)
            if m:
                state, speed, channel, repeat = m.groups()
                keys.add((int(speed), state.upper(), "Vx" if channel.lower()=="vx" else "C1", int(repeat)))
        if not keys:
            continue
        if len(keys) != 1:
            raise ValueError("conflicting publisher filename aliases")
        key = keys.pop()
        if key in selected:
            raise ValueError("ambiguous publisher filename: " + str(key))
        selected[key] = f
    speeds = sorted({k[0] for k in selected})
    if len(speeds) != 4 or 50 not in speeds:
        raise ValueError("unexpected speed-setpoint inventory: " + str(speeds))
    expected = {(speed, state, channel, rep) for speed in speeds for state in ("H","BD")
                for channel in N for rep in range(1,6)}
    if set(selected) != expected:
        missing = expected-set(selected)
        nearby = []
        for f in files:
            x = f["dataFile"]
            names = [x.get("originalFileName") or "", x.get("filename") or ""]
            if any(f"F{speed}" in name.upper() and state+"_F" in name.upper() and channel.upper() in name.upper() for speed,state,channel,rep in missing for name in names):
                nearby.append({"file_id":x["id"],"filename":names[1],"original_filename":names[0],"directory":f.get("directoryLabel")})
        print(json.dumps({"missing_keys":sorted(missing),"nearby_metadata":nearby[:80]}),flush=True)
        if missing != {(60, "H", "C1", 1)} or set(selected)-expected:
            raise ValueError("unexpected inventory deviation: " + str(sorted(missing)))
    if len({f["dataFile"]["id"] for f in selected.values()}) != len(selected):
        raise ValueError("duplicate publisher file id")
    return speeds, sorted((k,f) for k,f in selected.items() if k[0]!=50), sorted(expected-set(selected))

def extract(item):
    (speed,state,channel,rep),f = item
    x = f["dataFile"]
    if f.get("restricted") or x["filesize"] > 10*1024*1024:
        raise ValueError("restricted or oversized prescribed file")
    check = x["checksum"]
    if check["type"].upper() != "MD5":
        raise ValueError("unexpected publisher checksum")
    payload = fetch(ROOT+"access/datafile/"+str(x["id"])+"?format=original",10*1024*1024)
    if hashlib.md5(payload).hexdigest()!=check["value"].lower():
        raise ValueError("publisher original checksum mismatch")
    values = read_signal(payload,N[channel])
    return {"setpoint":speed,"state":state,"channel":channel,"repeat":rep,
            "file_id":x["id"],"publisher_md5":check["value"],"sha256":hashlib.sha256(payload).hexdigest(),
            "bytes":len(payload),"n":len(values),"features":features(values)}

def summarize_available(rows, paired_only=False):
    out = {}
    for channel in N:
        out[channel] = {}
        for name in FEATURES:
            h = [r["features"][name] for r in rows if r["state"]=="H" and r["channel"]==channel and (not paired_only or channel!="C1" or r["repeat"]!=1)]
            d = [r["features"][name] for r in rows if r["state"]=="BD" and r["channel"]==channel and (not paired_only or channel!="C1" or r["repeat"]!=1)]
            expected = (4,4 if paired_only else 5) if channel=="C1" else (5,5)
            if (len(h),len(d)) != expected:
                raise ValueError("unexpected incomplete-condition counts")
            def describe(v):
                mean=statistics.fmean(v)
                sd=statistics.stdev(v)
                return {"min":min(v),"max":max(v),"mean":mean,"sample_sd":sd,"cv":sd/mean}
            pairs=[float(y>x)+0.5*float(y==x) for x in h for y in d]
            ratio=statistics.fmean(d)/statistics.fmean(h)
            out[channel][name]={"healthy":describe(h),"bearing_defect":describe(d),
                "healthy_n":len(h),"damaged_n":len(d),"pair_count":len(pairs),
                "pair_direction_fraction":statistics.fmean(pairs),
                "damaged_to_healthy_mean_ratio":ratio,
                "ranges_disjoint":max(h)<min(d) or max(d)<min(h),
                "same_mean_direction_as_f50":((ratio>1)-(ratio<1))==F50_DIRECTION[channel][name]}
    return out

def main():
    assert PATTERN.fullmatch("BD_F50_T_Vx_5.csv")
    assert PATTERN.fullmatch("H_F60_T_C1_1.tab")
    assert not PATTERN.fullmatch("BD_F50_S_Vx.csv")
    v = json.loads(fetch(ROOT+"datasets/:persistentId/?persistentId=doi:"+DOI,20*1024*1024))["data"]["latestVersion"]
    if (v["versionNumber"],v["versionMinorNumber"])!=(3,0):
        raise ValueError("publisher version changed")
    speeds,items,missing=plan(v["files"])
    print(json.dumps({"inventory_setpoints":speeds,"selected_new_files":len(items),
                      "file_ids":[f["dataFile"]["id"] for _,f in items]}),flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(extract,items))
    expected_count=60-len(missing)
    expected_values=6300000-sum(N[key[2]] for key in missing)
    if len(rows)!=expected_count or len({r["sha256"] for r in rows})!=expected_count or sum(r["n"] for r in rows)!=expected_values:
        raise ValueError("incomplete or duplicate signal cohort")
    comparisons={}
    for speed in speeds:
        if speed==50:
            continue
        subset=[r for r in rows if r["setpoint"]==speed]
        summary=summarize_available(subset) if missing and speed==60 else summarize(subset)
        for channel in N:
            for name in FEATURES:
                s=summary[channel][name]
                ratio=s["damaged_to_healthy_mean_ratio"]
                direction=(ratio>1)-(ratio<1)
                s["same_mean_direction_as_f50"]=direction==F50_DIRECTION[channel][name]
        comparisons[str(speed)]=summary
    sensitivity=summarize_available([r for r in rows if r["setpoint"]==60], paired_only=True)["C1"] if missing else None
    out={"doi":DOI.lower(),"version":"3.0","source_scope":"same laboratory rig, three additional speed setpoints",
         "reference_f50_run":48803689630,"setpoints":speeds,"original_complete_protocol_pass":not missing,
         "missing_keys":missing,"disposition":"PARTIAL_INVENTORY_DESCRIPTIVE" if missing else "COMPLETE_INVENTORY_DESCRIPTIVE",
         "f60_c1_matched_repeat_sensitivity":sensitivity,"new_files_verified":len(rows),
         "finite_values":sum(r["n"] for r in rows),"signals":rows,"new_setpoint_summaries":comparisons,
         "same_mean_direction_count":sum(s["same_mean_direction_as_f50"] for v in comparisons.values() for c in v.values() for s in c.values()),
         "disjoint_range_count":sum(s["ranges_disjoint"] for v in comparisons.values() for c in v.values() for s in c.values()),
         "comparison_count":18,"model_trained":False,"model_scored":False,"time_vectors_verified":False,
         "independent_physical_units_verified":False,"independent_ev_validation":False,"raw_payload_retained":False}
    print(json.dumps(out,sort_keys=True,allow_nan=False),flush=True)

if __name__=="__main__":
    main()
