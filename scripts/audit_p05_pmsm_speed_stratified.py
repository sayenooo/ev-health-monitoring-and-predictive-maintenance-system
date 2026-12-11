"""Predeclared speed-stratified descriptive comparison; no model or threshold fit."""
import json
from pathlib import Path
import numpy as np
from audit_p05_pmsm_paired_schema import PINS, inspect
from probe_p05_pmsm_alternative import ZENODO
from probe_p05_pmsm_metadata import fetch

EDGES = tuple(range(500, 5001, 500))
MIN_COUNT = 10000
MAX_SPEED_ERROR = 100.0
PHASES = tuple(f"Currents_SubSys{i}_{phase}" for i in (1,2) for phase in "ABC")
FEATURES = ("rms_sub1", "rms_sub2", "imbalance_sub1", "imbalance_sub2",
            "subsystem_rms_difference", "phase_sum_rms_sub1", "phase_sum_rms_sub2")
def rms(x, axis=None):
    return np.sqrt(np.mean(np.square(x), axis=axis))

def summarize(arrays):
    keys = ("Time","Speed_rpm","Speed_requred_rpm",*PHASES)
    x = {k:np.asarray(arrays[k], dtype=np.float64).reshape(-1) for k in keys}
    n = len(x["Time"])
    if n < 2 or any(len(v)!=n or not np.isfinite(v).all() for v in x.values()):
        raise ValueError("invalid numeric signals")
    dt = np.diff(x["Time"])
    if not np.all(np.abs(dt-0.0001)<=1e-7):
        raise ValueError("time grid mismatch")
    speed = x["Speed_rpm"]
    err = speed-x["Speed_requred_rpm"]
    phase = np.column_stack([x[k] for k in PHASES])
    rows = []
    for low, high in zip(EDGES[:-1], EDGES[1:]):
        mask = (speed>=low)&(speed<high)&(np.abs(err)<=MAX_SPEED_ERROR)
        count = int(mask.sum())
        row = {"speed_low_rpm":low, "speed_high_rpm":high, "samples":count}
        if count >= MIN_COUNT:
            p=phase[mask]
            r=rms(p,axis=0)
            a,b=float(np.mean(r[:3])),float(np.mean(r[3:]))
            row.update(mean_speed_rpm=float(speed[mask].mean()),
                       rms_tracking_error=float(rms(err[mask])),
                       rms_sub1=a,rms_sub2=b,
                       imbalance_sub1=float(np.ptp(r[:3])/a) if a>1e-12 else None,
                       imbalance_sub2=float(np.ptp(r[3:])/b) if b>1e-12 else None,
                       subsystem_rms_difference=abs(a-b)/(0.5*(a+b)) if a+b>2e-12 else None,
                       phase_sum_rms_sub1=float(rms(p[:,:3].sum(axis=1))),
                       phase_sum_rms_sub2=float(rms(p[:,3:].sum(axis=1))))
        rows.append(row)
    return {"sample_count":n,"duration_s":float(x["Time"][-1]-x["Time"][0]),
            "dt_min":float(dt.min()),"dt_max":float(dt.max()),
            "bins":rows,"eligible_samples":sum(y["samples"] for y in rows if y["samples"]>=MIN_COUNT)}

def self_test():
    n=20000
    t=np.arange(n)*0.0001
    x={"Time":t,"Speed_rpm":np.full(n,750.),"Speed_requred_rpm":np.full(n,750.)}
    for i,k in enumerate(PHASES):
        x[k]=np.sin(2*np.pi*50*t+2*np.pi*(i%3)/3)
    r=summarize(x)
    assert r["bins"][0]["samples"]==n and r["eligible_samples"]==n
    assert abs(r["bins"][0]["rms_sub1"]-2**-0.5)<1e-10
    assert r["bins"][0]["imbalance_sub1"]<1e-10
    assert r["bins"][0]["phase_sum_rms_sub1"]<1e-10
    x["Speed_requred_rpm"]+=101
    assert summarize(x)["eligible_samples"]==0

def main():
    self_test()
    meta,_=fetch(ZENODO)
    if str(meta["id"])!="13889418" or meta["metadata"]["license"]["id"]!="cc-by-4.0":
        raise ValueError("publisher mismatch")
    entries={x["key"]:x for x in meta["files"]}
    records=[]
    for (load,state),pin in PINS.items():
        name=f"spd10-5000rpm_flt{'0z' if state==0 else '1zu'}_{load}NM.mat"
        data=inspect(entries[name],pin,load,state,feature_fn=summarize)
        records.append({k:v for k,v in data.items() if k not in ("schema","qc")})
    pairs=[]
    for load in (0,20,35):
        a,b=[x for x in records if x["load_nm"]==load]
        if (a["shorted_turns"],b["shorted_turns"])!=(0,1):
            raise ValueError("pair order")
        for h,f in zip(a["features"]["bins"],b["features"]["bins"]):
            if h["speed_low_rpm"]!=f["speed_low_rpm"]:
                raise ValueError("bin mismatch")
            if min(h["samples"],f["samples"])<MIN_COUNT:
                continue
            pairs.append({"load_nm":load,"speed_low_rpm":h["speed_low_rpm"],
                          "healthy_n":h["samples"],"fault_n":f["samples"],
                          "mean_speed_difference_rpm":f["mean_speed_rpm"]-h["mean_speed_rpm"],
                          "fault_minus_healthy":{k:f[k]-h[k] if f[k] is not None and h[k] is not None else None for k in FEATURES}})
    result={"status":"PASS_DESCRIPTIVE" if pairs else "NO_COMPARABLE_BINS",
            "synthetic_self_test":True,"records":records,"pairs":pairs,"matched_bins":len(pairs),
            "physical_motor_count_publisher":1,"model_fit":False,"threshold_selected":False,
            "scientific_acceptance":False,"raw_signals_retained":False,
            "scope":"same motor, nominal load and actual speed strata; no independent repetitions or inference"}
    raw=json.dumps(result,indent=2,sort_keys=True,allow_nan=False)
    print(raw,flush=True)
    Path("p05_pmsm_speed_stratified.json").write_text(raw+"\n")
    if not pairs:
        raise SystemExit(1)
if __name__=="__main__":
    main()
