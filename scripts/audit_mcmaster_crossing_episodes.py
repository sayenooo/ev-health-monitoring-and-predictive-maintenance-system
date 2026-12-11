"""Secondary episode-level audit of the frozen McMaster peak prediction experiment."""
import hashlib,io,json,zipfile
from pathlib import Path
import numpy as np
from scipy.io import loadmat
from experiment_mcmaster_thermal_forecast import (
    ARCHIVE_SHA,PIN,PINS,ROOT,fetch,require,FAMILIES,HISTORY,HORIZON,STRIDE,
    windows,check,crossing,make_pipeline,StandardScaler,Ridge)

def episodes(t,z,idx,pred,ref):
    # Only observed contiguous upward transitions. A high value after a gap or
    # at recording start has unknown onset and is not an observed crossing.
    events=t[1:][(np.diff(t)==1)&(z[:-1]<ref)&(z[1:]>=ref)]
    times=t[idx]
    at=z[idx]<ref
    risk_times=times[at]
    eligible=[int(e) for e in events if np.any((risk_times<e)&(risk_times>=e-HORIZON))]
    eligible_set=set(eligible)
    groups=[]
    for ti,flag in zip(times,at&(pred>=ref)):
        if flag:
            if not groups or ti-groups[-1][-1]!=STRIDE:
                groups.append([])
            groups[-1].append(int(ti))
    leads={}
    true_groups=0
    for group in groups:
        matched=False
        for e in eligible_set:
            valid=[e-ti for ti in group if 0<e-ti<=HORIZON]
            if valid:
                leads[e]=max(leads.get(e,0),max(valid))
                matched=True
        true_groups+=int(matched)
    # Complete future spans required by windows; a 10-s exposure proxy per
    # eligible at-risk decision, not the wall-clock recording duration.
    exposure=len(risk_times)*STRIDE/3600
    return {"observed_upcrossings":len(events),"evaluable_upcrossings":len(eligible),
        "unknown_or_no_opportunity_upcrossings":len(events)-len(eligible),
        "detected_upcrossings":len(leads),"episode_recall":len(leads)/len(eligible) if eligible else None,
        "alert_episodes":len(groups),"matched_alert_episodes":true_groups,
        "unmatched_alert_episodes":len(groups)-true_groups,
        "at_risk_decisions":len(risk_times),"eligible_decision_exposure_hours":exposure,
        "unmatched_alert_episodes_per_exposure_hour":(len(groups)-true_groups)/exposure if exposure else None,
        "lead_seconds":sorted(leads.values())}

def selftest():
    t=np.arange(401);z=np.full(401,20.);z[200:220]=30
    idx=np.arange(60,281,10);pred=np.full(len(idx),20.);pred[(idx>=100)&(idx<=130)]=30
    pred[idx==260]=30
    x=episodes(t,z,idx,pred,25)
    assert x["observed_upcrossings"]==x["evaluable_upcrossings"]==x["detected_upcrossings"]==1
    assert x["alert_episodes"]==2 and x["unmatched_alert_episodes"]==1 and x["lead_seconds"]==[100]
    t[200:]+=180
    assert episodes(t,z,idx,pred,25)["observed_upcrossings"]==0

def main():
    check();selftest()
    root=Path(__file__).resolve().parents[1]
    schema=json.loads((root/"reports/p07_mcmaster_thermal_signals_20261212.json").read_text())
    prior=json.loads((root/"reports/p07_mcmaster_thermal_forecast_20261212.json").read_text())
    expected={r["member"]:r for r in schema["members"]}
    previous={f["test_family"]:f for f in prior["folds"]}
    _,size,md5=PINS[PIN]
    data=fetch(ROOT+"access/datafile/"+str(PIN)+"?format=original",size)
    require(len(data)==size and hashlib.md5(data).hexdigest()==md5 and hashlib.sha256(data).hexdigest()==ARCHIVE_SHA,"archive pin")
    records={}
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        members=[n for n in z.namelist() if not n.endswith("/")]
        require(len(members)==14 and set(members)==set(expected) and z.testzip() is None,"archive parity")
        for name in members:
            payload=z.read(name)
            require(hashlib.sha256(payload).hexdigest()==expected[name]["sha256"],"member pin")
            a=loadmat(io.BytesIO(payload),variable_names=["Temptime","CellTemp_R"],verify_compressed_data_integrity=True)
            t=a["Temptime"].reshape(-1).astype(float);temp=a["CellTemp_R"]
            require(temp.shape==(len(t),72) and np.isfinite(temp).all() and np.isfinite(t).all() and np.all(np.diff(t)>0),"schema")
            fam=name.rsplit("/",1)[-1].split("_")[0]
            require(fam in FAMILIES,"family")
            records[name]={"family":fam,"t":t,"z":temp.max(axis=1),"windows":windows(t,temp)}
    folds=[]
    for fam in FAMILIES:
        train=[x for x in records.values() if x["family"]!=fam]
        w=[row for x in train for row in x["windows"]]
        X=np.stack([r[1] for r in w]);cur=np.array([r[2] for r in w]);y=np.array([r[5] for r in w])
        ref=float(np.quantile(np.concatenate([x["z"] for x in train]),.95))
        require(ref==previous[fam]["training_only_reference_c"],"reference parity")
        m=make_pipeline(StandardScaler(),Ridge(alpha=10.0)).fit(X,y-cur)
        prior_runs={r["run"]:r for r in previous[fam]["runs"]}
        runs=[]
        for name,x in records.items():
            if x["family"]!=fam:continue
            w=x["windows"];idx=np.array([r[0] for r in w]);xx=np.stack([r[1] for r in w])
            cur=np.array([r[2] for r in w]);actual=np.array([r[5] for r in w])
            preds={"persistence":cur,"linear_trend":np.maximum(cur,[r[3] for r in w]),
                   "ridge_delta":np.maximum(cur,cur+m.predict(xx))}
            require(len(w)==prior_runs[name]["origins"],"origin parity")
            results={}
            for model,p in preds.items():
                require(crossing(actual,p,cur,ref)==prior_runs[name]["metrics"]["reference_crossing"][model],"confusion parity")
                results[model]=episodes(x["t"],x["z"],idx,p,ref)
            runs.append({"run":name,"reference_c":ref,"origins":len(w),"models":results})
        folds.append({"test_family":fam,"runs":runs})
    all_runs=[r for f in folds for r in f["runs"]]
    require(len(all_runs)==14 and sum(r["origins"] for r in all_runs)==3632,"coverage")
    aggregate={}
    for model in ("persistence","linear_trend","ridge_delta"):
        rows=[r["models"][model] for r in all_runs]
        keys=("observed_upcrossings","evaluable_upcrossings","unknown_or_no_opportunity_upcrossings","detected_upcrossings","alert_episodes","matched_alert_episodes","unmatched_alert_episodes","at_risk_decisions","eligible_decision_exposure_hours")
        a={k:sum(r[k] for r in rows) for k in keys}
        a["episode_recall"]=a["detected_upcrossings"]/a["evaluable_upcrossings"] if a["evaluable_upcrossings"] else None
        a["unmatched_alert_episodes_per_exposure_hour"]=a["unmatched_alert_episodes"]/a["eligible_decision_exposure_hours"] if a["eligible_decision_exposure_hours"] else None
        leads=[v for r in rows for v in r["lead_seconds"]]
        a["lead_seconds_summary"]={"n":len(leads),"min":min(leads),"median":float(np.median(leads)),"max":max(leads)} if leads else {"n":0}
        aggregate[model]=a
    print(json.dumps({"scope":"secondary same-pack observed reference upcrossing episode audit","source_sha256":ARCHIVE_SHA,
        "folds":folds,"aggregate":aggregate,"previous_window_confusion_parity":True,
        "synthetic_guards_passed":True,"oem_threshold_verified":False,"physical_fault_onset_verified":False,
        "independent_ev_validation":False,"model_promoted":False,"raw_records_published":False},sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":main()
