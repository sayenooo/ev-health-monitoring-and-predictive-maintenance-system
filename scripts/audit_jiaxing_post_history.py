"""Exploratory Jiaxing post-history baseline on previously exposed temporal holdout."""
import argparse, collections, datetime as dt, csv, hashlib, io, json, math, zipfile
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import brier_score_loss
from audit_jiaxing_start_clock_baseline import FILE,SIZE,MD5,SHA,FLAGS,TECH,flag,stamp,family,features,label,thresholds,metrics,request
B1=dt.datetime(2021,3,14); B2=dt.datetime(2021,8,7)
DAY=dt.timedelta(days=1)
# Conservative assumed posting delay, not verified source receipt.
LAG=dt.timedelta(hours=24)
def historical(rows,lag=LAG):
    # Row: start, end, recorded family, released post key.
    ordered=sorted(range(len(rows)),key=lambda i:rows[i][0])
    available=sorted(range(len(rows)),key=lambda i:rows[i][1])
    states={};out={};j=0;qc=collections.Counter()
    for i in ordered:
        start,end,fam,post=rows[i]
        cutoff=start-lag
        while j<len(available) and rows[available[j]][1]<cutoff:
            k=available[j];a,e,f,p=rows[k];j+=1
            if p=="" or a>e:continue
            if e>=start or k==i:raise ValueError("future/self history")
            state=states.setdefault(p,[0,0,None,collections.deque(),0])
            fault=int(f in TECH)
            state[0]+=1;state[1]+=fault
            if fault:state[2]=e
            state[3].append((e,fault));state[4]+=fault
        st=states.get(post) if post else None
        if st is None:
            qc["cold_start"]+=1;out[i]=[0,.1,0,.1,math.log1p(365),1];continue
        while st[3] and st[3][0][0]<cutoff-30*DAY:
            _,v=st[3].popleft();st[4]-=v
        n,f,last,q,recent=st
        age=min(365,(start-last).total_seconds()/86400) if last is not None else 365
        out[i]=[math.log1p(n),(f+1)/(n+10),math.log1p(len(q)),(recent+1)/(len(q)+10),math.log1p(age),int(last is None)]
        qc["with_history"]+=1
    return out,qc
def self_test():
    t=dt.datetime(2020,1,3)
    rows=[(t-2*DAY,t-2*DAY,"is_EV_fault","A"),(t-DAY,t-DAY,"is_EV_fault","A"),
          (t,t+DAY,"is_full_charge","A"),(t,t+DAY,"is_EV_fault","B"),
          (t-DAY,t+DAY,"is_EV_fault","A")]
    h,q=historical(rows)
    assert h[2][0]==math.log1p(1) and h[2][1]==2/11
    assert h[3][0]==0 and h[3][5]==1
    assert h[0][0]==0
    assert h[4][0]==0
    assert historical(rows,dt.timedelta(0))[0][2][0]==math.log1p(2)
    changed=list(rows);changed[2]=(t,t+DAY,"is_EV_fault","A")
    assert historical(changed)[0][2]==h[2]
    print("history guards passed",flush=True)
def load():
    with request(f"https://api.figshare.com/v2/file/download/{FILE}") as f:raw=f.read(SIZE+1)
    if len(raw)!=SIZE or hashlib.md5(raw).hexdigest()!=MD5 or hashlib.sha256(raw).hexdigest()!=SHA:raise ValueError("source pin")
    rows=[];qc=collections.Counter()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if z.testzip() is not None:raise ValueError("CRC")
        with z.open("Dataset/Charging_Data.csv") as f:
            for r in csv.DictReader(io.TextIOWrapper(f,encoding="gb18030",errors="strict",newline=""),strict=True):
                qc["rows"]+=1
                start,end=stamp(r["Start Time"]),stamp(r["End Time"])
                fam=family([flag(r[k]) for k in FLAGS],flag(r["is_abnormal"]))
                if end<start or start.tzinfo is not None or end.tzinfo is not None or fam not in FLAGS:raise ValueError("source clock/flag")
                post=r["Charging Post ID"].strip()
                qc["missing_post"]+=int(not post)
                rows.append((start,end,fam,post))
    if qc["rows"]!=441077:raise ValueError("source count")
    return rows,qc
def run():
    rows,qc=load();hist,hqc=historical(rows);split=[[],[],[]]
    for i,(start,end,fam,post) in enumerate(rows):
        k=0 if start<B1 else 1 if start<B2 else 2
        if k<2 and start+dt.timedelta(minutes=30)>[B1,B2][k]:
            qc["purged_boundary"]+=1;continue
        split[k].append(i)
    if [len(x) for x in split]!=[218961,95335,126757]:raise ValueError("prior split parity")
    # Compare calendar-only with calendar+six derived history features on identical sets.
    results={}
    for m in (5,10,15):
        blocks=[]
        for ids in split:
            ix=[i for i in ids if (rows[i][1]-rows[i][0]).total_seconds()>60*m]
            x=np.asarray([features(rows[i][0])+hist[i] for i in ix],dtype=float)
            y=np.asarray([label((rows[i][1]-rows[i][0]).total_seconds(),rows[i][2],m) for i in ix],dtype=int)
            blocks.append((x,y))
        (x0,y0),(x1,y1),(x2,y2)=blocks
        if len(y2)!={5:104970,10:98787,15:91811}[m]:raise ValueError("prior landmark parity")
        d={}
        for name,n in (("calendar",4),("calendar_history",10)):
            # Calendar reproduces prior unscaled model; scale historical model on FIT only.
            lr=LogisticRegression(C=1,solver="lbfgs",max_iter=1000,random_state=0)
            model=lr if n==4 else make_pipeline(StandardScaler(),lr)
            model.fit(x0[:,:n],y0)
            if lr.n_iter_[0]>=1000:raise ValueError("convergence")
            p1=model.predict_proba(x1[:,:n])[:,1];p2=model.predict_proba(x2[:,:n])[:,1];cut=thresholds(y1,p1)
            prior=np.full(len(y2),y0.mean())
            d[name]=dict(threshold=cut,calibration=metrics(y1,p1,cut),test=metrics(y2,p2,cut),
                         brier_relative_improvement_vs_prior=float(1-brier_score_loss(y2,p2)/brier_score_loss(y2,prior)))
        results[str(m)]=d
    return dict(status="JIAXING_EXPLORATORY_POST_HISTORY",source_sha256=SHA,qc=qc,history_qc=hqc,
        split_sizes=[len(x) for x in split],post_keys=len({r[3] for r in rows if r[3]}),
        assumed_reporting_lag_hours=24,history_update="strictly completed before start minus 24h; online retrospective replay",
        history_features=["log_lifetime_completed_count","smoothed_lifetime_fault_rate","log_30d_completed_count","smoothed_30d_fault_rate","log_capped_days_since_fault","no_prior_fault"],
        history_smoothing="Beta(1,9) fixed",results=results,previous_holdout_exposed=True,
        physical_post_identity_verified=False,receipt_clock_verified=False,prospective_activity_verified=False,
        healthcar_target_mapping_verified=False,independent_network_verified=False,model_promoted=False,scientific_acceptance=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    self_test();z=run()
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print("RECEIPT_JSON="+json.dumps(z,separators=(",",":"),allow_nan=False),flush=True)
