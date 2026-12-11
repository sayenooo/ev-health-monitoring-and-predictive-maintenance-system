"""Retrospective McMaster warning-policy replay, no model selection or physical fault claim."""
import hashlib,io,json,zipfile
from pathlib import Path
import numpy as np
from scipy.io import loadmat
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from experiment_mcmaster_thermal_forecast import (
    ARCHIVE_SHA,PIN,PINS,ROOT,DOI,fetch,require,check,windows,metric,crossing,
    HISTORY,HORIZON,STRIDE,FAMILIES
)

def score_policy(y,cur,flag,reference,origins,t,maxima):
    risk=cur<reference; actual=y>=reference
    p=flag & risk
    a=actual & risk
    tp=int((p&a).sum()); fp=int((p&~a).sum())
    fn=int((~p&a).sum()); tn=int((~p&~a&risk).sum())
    # Attribute each positive origin to its FIRST future sampled upward crossing.
    # Count distinct sample indices, not overlapping windows or physical faults.
    events={}
    for k in np.flatnonzero(a):
        i=origins[k]
        future=np.flatnonzero(maxima[i+1:i+HORIZON+1]>=reference)
        require(len(future)>0,"positive target without crossing")
        e=i+1+int(future[0])
        require(maxima[e-1]<reference and t[e]-t[e-1]==1,"not observed upward crossing")
        lead=float(t[e]-t[i])
        events.setdefault(e,[]).append((bool(p[k]),lead))
    leads=[max(l for hit,l in vals if hit) for vals in events.values() if any(hit for hit,l in vals)]
    return dict(at_risk=int(risk.sum()),positive=int(a.sum()),tp=tp,fp=fp,fn=fn,tn=tn,
        recall=tp/(tp+fn) if tp+fn else None,fpr=fp/(fp+tn) if fp+tn else None,
        precision=tp/(tp+fp) if tp+fp else None,
        observed_first_crossing_count=len(events),detected_first_crossing_count=len(leads),
        earliest_warning_lead_seconds=sorted(leads))

def main():
    check()
    old=json.loads(Path("reports/p07_mcmaster_thermal_forecast_20261212.json").read_text())
    schema=json.loads(Path("reports/p07_mcmaster_thermal_signals_20261212.json").read_text())
    pins={r["member"]:r["sha256"] for r in schema["members"]}
    _,size,md5=PINS[PIN]
    data=fetch(ROOT+"access/datafile/"+str(PIN)+"?format=original",size)
    require(len(data)==size and hashlib.md5(data).hexdigest()==md5 and hashlib.sha256(data).hexdigest()==ARCHIVE_SHA,"archive pin")
    records={}
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        require(z.testzip() is None,"CRC")
        names=[x for x in z.namelist() if not x.endswith("/")]
        require(set(names)==set(pins),"member parity")
        for name in names:
            blob=z.read(name)
            require(hashlib.sha256(blob).hexdigest()==pins[name],"member pin")
            a=loadmat(io.BytesIO(blob),variable_names=["Temptime","CellTemp_R"],verify_compressed_data_integrity=True)
            t=a["Temptime"].reshape(-1); temp=a["CellTemp_R"]
            require(temp.shape==(len(t),72) and np.isfinite(temp).all() and np.isfinite(t).all() and np.all(np.diff(t)>0),"schema")
            family=name.rsplit("/",1)[-1].split("_")[0]
            records[name]=dict(family=family,t=t,maxima=temp.max(axis=1),windows=windows(t,temp))
    results=[]
    for fold in old["folds"]:
        family=fold["test_family"]
        train=[x for x in records.values() if x["family"]!=family]
        w=[row for x in train for row in x["windows"]]
        X=np.stack([r[1] for r in w]); cur=np.array([r[2] for r in w])
        y=np.array([r[5] for r in w])-cur
        model=make_pipeline(StandardScaler(),Ridge(alpha=10.0)).fit(X,y)
        reference=float(np.quantile(np.concatenate([x["maxima"] for x in train]),.95))
        require(reference==fold["training_only_reference_c"],"reference parity")
        for prior in fold["runs"]:
            name=prior["run"]; x=records[name]; rows=x["windows"]
            require(x["family"]==family and len(rows)==prior["origins"],"fold parity")
            xx=np.stack([r[1] for r in rows]); current=np.array([r[2] for r in rows])
            y=np.array([r[5] for r in rows]); origins=np.array([r[0] for r in rows])
            trend=np.maximum(current,np.array([r[3] for r in rows]))
            ridge=np.maximum(current,current+model.predict(xx))
            for key,p in (("linear_trend",trend),("ridge_delta",ridge)):
                require(abs(metric(y,p)["mae_c"]-prior["metrics"]["peak"][key]["mae_c"])<1e-9,"MAE parity")
                require(crossing(y,p,current,reference)==prior["metrics"]["reference_crossing"][key],"crossing parity")
            tr=trend>=reference; ri=ridge>=reference
            flags={"trend":tr,"ridge":ri,"either":tr|ri,"both":tr&ri}
            policies={k:score_policy(y,current,v,reference,origins,x["t"],x["maxima"]) for k,v in flags.items()}
            require(len({p["observed_first_crossing_count"] for p in policies.values()})==1,"event count parity")
            results.append(dict(run=name,family=family,origins=len(rows),reference_c=reference,policies=policies))
    require(len(results)==14 and sum(r["origins"] for r in results)==3632,"coverage parity")
    summary={}
    for k in ("trend","ridge","either","both"):
        vals=[r["policies"][k] for r in results]
        c={f:sum(v[f] for v in vals) for f in ("at_risk","positive","tp","fp","fn","tn","observed_first_crossing_count","detected_first_crossing_count")}
        leads=[l for v in vals for l in v["earliest_warning_lead_seconds"]]
        summary[k]={**c,"recall":c["tp"]/c["positive"],"fpr":c["fp"]/(c["fp"]+c["tn"]),
            "precision":c["tp"]/(c["tp"]+c["fp"]) if c["tp"]+c["fp"] else None,
            "earliest_warning_lead_seconds":sorted(leads)}
    require(summary["trend"]["positive"]==36 and summary["trend"]["tp"]==30 and summary["ridge"]["tp"]==19,"prior aggregate parity")
    out=dict(doi=DOI,archive_sha256=ARCHIVE_SHA,scope="previously exposed same-pack descriptive policy replay",
        numeric_forecast="unchanged ridge peak",policies=summary,runs=results,
        prior_parity=True,physical_fault_events_verified=False,policy_selected=False,model_promoted=False,
        oem_threshold_verified=False,independent_field_validation=False)
    print(json.dumps(out,sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":
    main()
