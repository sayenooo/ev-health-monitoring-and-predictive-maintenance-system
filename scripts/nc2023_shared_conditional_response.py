"""NC2023-only whole-source conditional response study, not a forecast.

All 347 released IDs were exposed previously. No EVBattery access, production
artifact or independent acceptance. Reads only SHA-pinned public NC2023 bytes
using the existing restricted reader (not a general security sandbox).
"""
import argparse
import collections
import hashlib
import heapq
import json
from pathlib import Path
import sys
import tarfile
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(REPO/"components/battery/ev_validation/scripts"))
from shared_channel_source_ablation import load_development, roles, BRANDS
from develop_profiles_v7 import cut, metrics
from screen_evbattery_nc2023_overlap import EXPOSED, EXPECTED_SOURCE_SNIPPETS, verify, is_snippet_member, load, fingerprint

SAMPLE=256
RESPONSE_NAMES=("cell_midpoint_delta","temperature_midpoint_delta","mean_cell_spread","mean_temperature_spread")

def window(a):
    a=np.asarray(a,dtype=np.float64)
    if a.shape!=(128,8) or not np.isfinite(a).all():
        return None
    if np.any(np.diff(a[:,7])<=0) or np.any(a[:,3]<a[:,4]) or np.any(a[:,5]<a[:,6]):
        return None
    i,s=a[:,1],a[:,2]
    v=(a[:,3]+a[:,4])/2
    t=(a[:,5]+a[:,6])/2
    x=np.array([i.mean(),i.std(),s.mean(),s[-1]-s[0],v[0],t[0]])
    y=np.array([v[-1]-v[0],t[-1]-t[0],(a[:,3]-a[:,4]).mean(),(a[:,5]-a[:,6]).mean()])
    return x,y

def design(x):
    return np.column_stack((x,x[:,0]*x[:,2],x[:,0]**2,x[:,2]**2))

def collect(directory,data):
    lookup={(row.profile,int(row.car)):idx for idx,row in data.iterrows()}
    owners={}
    cross=set()
    heaps=collections.defaultdict(list)
    audits=[]
    for brand in BRANDS:
        name=f"battery_{brand}.tar.gz"
        path=directory/name
        verify(path,EXPOSED[name])
        seen=set()
        n=clean=0
        with tarfile.open(path,"r|gz") as t:
            for member in t:
                if not is_snippet_member(member):
                    continue
                if member.size>1024*1024:
                    raise ValueError("unexpected member size")
                a,meta=load(t.extractfile(member).read())
                uid=lookup[(brand,int(meta["car"]))]
                seen.add(uid)
                n+=1
                a=np.asarray(a,dtype=np.float64)
                xy=window(a)
                if xy is None:continue
                clean+=1
                h=fingerprint(a)
                if h in owners and owners[h]!=uid:cross.add(h)
                owners.setdefault(h,uid)
                rank=int.from_bytes(hashlib.sha256(member.name.encode()).digest()[:8],"big")
                heap=heaps[uid]
                item=(-rank,n,h,*xy)
                if len(heap)<SAMPLE:heapq.heappush(heap,item)
                elif rank < -heap[0][0]:heapq.heapreplace(heap,item)
        if n!=EXPECTED_SOURCE_SNIPPETS[name] or seen!=set(data.index[data.profile==brand]):
            raise ValueError("incomplete source inventory: "+brand)
        audits.append(dict(source=brand,raw_windows=n,clean_windows_before_duplicate_filter=clean,
                           rejected_qc=n-clean,released_ids=len(seen)))
        print("source scanned",brand,n,flush=True)
    rows=[]
    removed_cross=removed_within=0
    for uid in data.index:
        kept=set()
        for _,_,h,x,y in sorted(heaps[uid],key=lambda a:(-a[0],a[1])):
            if h in cross:removed_cross+=1;continue
            if h in kept:removed_within+=1;continue
            kept.add(h)
            rows.append((uid,x,y))
        if not kept:raise ValueError("vehicle with no usable sample; refusing denominator shrinkage")
    return (np.array([r[0] for r in rows]),design(np.stack([r[1] for r in rows])),
            np.stack([r[2] for r in rows]),dict(sources=audits,clean_cross_owner_hashes=len(cross),
            sampled_cross_owner_removed=removed_cross,sampled_same_owner_duplicates_removed=removed_within,
            sampled_windows=len(rows),released_ids=len(data)))

def fit_scores(X,Y,uids,normal_ids,method):
    mask=np.isin(uids,list(normal_ids))
    if not mask.any() or set(uids[mask])!=set(normal_ids):
        raise ValueError("missing fit vehicle")
    unique,n=np.unique(uids[mask],return_counts=True)
    counts=dict(zip(unique,n))
    w=np.array([1/counts[c] for c in uids[mask]])
    w*=len(w)/w.sum()
    mean=np.average(Y[mask],axis=0,weights=w)
    sd=np.maximum(np.sqrt(np.average((Y[mask]-mean)**2,axis=0,weights=w)),1e-6)
    if method=="constant":
        pred=np.broadcast_to(mean,Y.shape)
    elif method=="ridge":
        scaler=StandardScaler().fit(X[mask],sample_weight=w)
        model=Ridge(alpha=10.).fit(scaler.transform(X[mask]),Y[mask],sample_weight=w)
        pred=model.predict(scaler.transform(X))
    else:raise ValueError("unsupported estimator")
    return np.max(np.abs(Y-pred)/sd,axis=1)

def aggregate(uids,scores,ids):
    result=[]
    for uid in ids:
        a=scores[uids==uid]
        if not len(a) or not np.isfinite(a).all():raise ValueError("unscored vehicle")
        result.append(float(np.quantile(a,.9)))
    return np.array(result)

def run(directory):
    data,_=load_development()
    uids,X,Y,audit=collect(directory,data)
    results=[]
    for held in BRANDS:
        fit,cal,test=roles(data,held)
        normal=set(fit.index[fit.label==0])
        if normal&set(cal.index) or normal&set(test.index):
            raise ValueError("fit leakage")
        for method in ("constant","ridge"):
            scores=fit_scores(X,Y,uids,normal,method)
            cs=aggregate(uids,scores,cal.index)
            ts=aggregate(uids,scores,test.index)
            threshold=cut(cs)
            if not np.isfinite(threshold):raise ValueError("invalid threshold")
            m=metrics(test.label,ts,ts>threshold)
            results.append(dict(held_source=held,method=method,fit_normal_vehicles=len(normal),
                 calibration_normal_vehicles=len(cal),threshold=threshold,**m,
                 numeric_gates_met=bool(m["auc"]>=.75 and m["recall"]>=.70 and m["fpr"]<=.10 and m["AP"]>m["prevalence"])))
    if len(results)!=6:raise ValueError("incomplete experiment")
    return dict(status="NC2023_CONDITIONAL_RESPONSE_DEVELOPMENT_ONLY",responses=list(RESPONSE_NAMES),
        sample_budget_per_vehicle=SAMPLE,model_evaluations=6,ridge_fits=3,audit=audit,results=results,
        evbattery_records_read=False,evbattery_outcomes_read=False,external_evaluation=False,
        prediction_horizon_validated=False,model_promotion=False,scientific_acceptance=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archives",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if a.output.exists():raise ValueError("fresh output required")
    report=run(a.archives)
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(report,f,indent=2,allow_nan=False)
        f.write("\n")
    print(json.dumps(report,indent=2,allow_nan=False),flush=True)
