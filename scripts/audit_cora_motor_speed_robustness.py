"""CORA speed-setpoint robustness: prespecified descriptive repeat comparisons."""
import hashlib
import json
import re
from concurrent.futures import ThreadPoolExecutor
from audit_cora_motor_source import ROOT, DOI, fetch
from audit_cora_motor_repeat_features import N, FEATURES, features, read_signal, summarize

# Direction of the previously observed F50 mean shift, frozen from run 48803689630.
F50_DIRECTION = {
    "Vx": {"centered_rms": -1, "pearson_kurtosis": 1, "crest_factor": 1},
    "C1": {"centered_rms": -1, "pearson_kurtosis": 1, "crest_factor": 1},
}
PATTERN = re.compile(r"(H|BD)_F(\d+)_T_(C1|Vx)_([1-5])\.csv", re.I)

def plan(files):
    selected = {}
    for f in files:
        x = f["dataFile"]
        m = PATTERN.fullmatch(x.get("originalFileName") or "")
        if not m:
            continue
        state, speed, channel, repeat = m.groups()
        key = (int(speed), state.upper(), "Vx" if channel.lower()=="vx" else "C1", int(repeat))
        if key in selected:
            raise ValueError("ambiguous publisher filename: " + str(key))
        selected[key] = f
    speeds = sorted({k[0] for k in selected})
    if len(speeds) != 4 or 50 not in speeds:
        raise ValueError("unexpected speed-setpoint inventory: " + str(speeds))
    expected = {(speed, state, channel, rep) for speed in speeds for state in ("H","BD")
                for channel in N for rep in range(1,6)}
    if set(selected) != expected:
        raise ValueError("incomplete prescribed inventory: " + str(sorted(expected-set(selected))))
    if len({f["dataFile"]["id"] for f in selected.values()}) != len(selected):
        raise ValueError("duplicate publisher file id")
    return speeds, sorted((k,f) for k,f in selected.items() if k[0]!=50)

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

def main():
    assert PATTERN.fullmatch("BD_F50_T_Vx_5.csv")
    assert not PATTERN.fullmatch("BD_F50_S_Vx.csv")
    v = json.loads(fetch(ROOT+"datasets/:persistentId/?persistentId=doi:"+DOI,20*1024*1024))["data"]["latestVersion"]
    if (v["versionNumber"],v["versionMinorNumber"])!=(3,0):
        raise ValueError("publisher version changed")
    speeds,items=plan(v["files"])
    print(json.dumps({"inventory_setpoints":speeds,"selected_new_files":len(items),
                      "file_ids":[f["dataFile"]["id"] for _,f in items]}),flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(extract,items))
    if len(rows)!=60 or len({r["sha256"] for r in rows})!=60 or sum(r["n"] for r in rows)!=6300000:
        raise ValueError("incomplete or duplicate signal cohort")
    comparisons={}
    for speed in speeds:
        if speed==50:
            continue
        summary=summarize([r for r in rows if r["setpoint"]==speed])
        for channel in N:
            for name in FEATURES:
                s=summary[channel][name]
                ratio=s["damaged_to_healthy_mean_ratio"]
                direction=(ratio>1)-(ratio<1)
                s["same_mean_direction_as_f50"]=direction==F50_DIRECTION[channel][name]
        comparisons[str(speed)]=summary
    out={"doi":DOI.lower(),"version":"3.0","source_scope":"same laboratory rig, three additional speed setpoints",
         "reference_f50_run":48803689630,"setpoints":speeds,"new_files_verified":len(rows),
         "finite_values":sum(r["n"] for r in rows),"signals":rows,"new_setpoint_summaries":comparisons,
         "same_mean_direction_count":sum(s["same_mean_direction_as_f50"] for v in comparisons.values() for c in v.values() for s in c.values()),
         "disjoint_range_count":sum(s["ranges_disjoint"] for v in comparisons.values() for c in v.values() for s in c.values()),
         "comparison_count":18,"model_trained":False,"model_scored":False,"time_vectors_verified":False,
         "independent_physical_units_verified":False,"independent_ev_validation":False,"raw_payload_retained":False}
    print(json.dumps(out,sort_keys=True,allow_nan=False),flush=True)

if __name__=="__main__":
    main()
