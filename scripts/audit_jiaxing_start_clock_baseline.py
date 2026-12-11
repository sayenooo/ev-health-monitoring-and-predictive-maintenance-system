"""Retrospective start-clock-only Jiaxing baseline; not HealthCar Charging B acceptance."""
import argparse, collections, csv, datetime as dt, hashlib, io, json, math, zipfile
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss, log_loss
from audit_jiaxing_outcome_landmarks import FILE,SIZE,MD5,SHA,FLAGS,flag,stamp,family,window,request

TECH={"is_nonsystem_fault","is_system_issue","is_EV_fault"}
def features(start):
    h=(start.hour*3600+start.minute*60+start.second)/86400
    w=start.weekday()/7
    return [math.sin(2*math.pi*h),math.cos(2*math.pi*h),math.sin(2*math.pi*w),math.cos(2*math.pi*w)]
def label(seconds,fam,m):
    if seconds<=60*m:return None
    return int(seconds<=1800 and fam in TECH)
def thresholds(y,p):
    # Fixed calibration-only rule: lowest threshold with empirical FPR <= .10.
    negatives=np.sort(p[y==0])
    if len(negatives)==0:raise ValueError("no calibration negatives")
    k=int(math.floor(.10*len(negatives)))
    cut=np.nextafter(negatives[len(negatives)-k-1],np.inf)
    if np.mean(p[y==0]>=cut)>.10+1e-12:raise ValueError("calibration FPR")
    return float(cut)
def metrics(y,p,t):
    if len(np.unique(y))!=2:raise ValueError("degenerate evaluation")
    pred=p>=t;pos=y==1;neg=~pos
    return dict(n=len(y),positives=int(pos.sum()),prevalence=float(pos.mean()),
        roc_auc=float(roc_auc_score(y,p)),average_precision=float(average_precision_score(y,p)),
        brier=float(brier_score_loss(y,p)),log_loss=float(log_loss(y,p,labels=[0,1])),
        recall=float(pred[pos].mean()),fpr=float(pred[neg].mean()),
        tp=int((pred&pos).sum()),fp=int((pred&neg).sum()),tn=int((~pred&neg).sum()),fn=int((~pred&pos).sum()))
def self_test():
    s=dt.datetime(2020,1,1,12)
    assert len(features(s))==4
    assert label(300,"is_EV_fault",5) is None
    assert label(301,"is_EV_fault",5)==1
    assert label(1800,"is_system_issue",15)==1
    assert label(1801,"is_EV_fault",15)==0
    assert label(1000,"is_other_fault",5)==0
    assert label(1000,"is_full_charge",5)==0
    y=np.array([0]*10+[1]);p=np.array([.5]*10+[.6]);assert thresholds(y,p)>.5
    print("8 synthetic guard scenarios passed",flush=True)
def load():
    with request(f"https://api.figshare.com/v2/file/download/{FILE}") as f:raw=f.read(SIZE+1)
    if len(raw)!=SIZE or hashlib.md5(raw).hexdigest()!=MD5 or hashlib.sha256(raw).hexdigest()!=SHA:raise ValueError("pinned payload mismatch")
    rows=[];qc=collections.Counter()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if z.testzip() is not None:raise ValueError("CRC")
        with z.open("Dataset/Charging_Data.csv") as f:
            for r in csv.DictReader(io.TextIOWrapper(f,encoding="gb18030",errors="strict",newline=""),strict=True):
                qc["rows"]+=1
                try:
                    start,end=stamp(r["Start Time"]),stamp(r["End Time"])
                    sec=(end-start).total_seconds()
                    if sec<0 or start.tzinfo is not None or end.tzinfo is not None:raise ValueError("clock")
                    fam=family([flag(r[k]) for k in FLAGS],flag(r["is_abnormal"]))
                    if fam not in FLAGS:raise ValueError("flags")
                except (ValueError,TypeError):
                    qc["excluded_invalid"]+=1;continue
                rows.append((start,sec,fam))
    if qc["rows"]!=441077:raise ValueError("source count")
    return rows,qc
def run():
    rows,qc=load()
    # Date boundaries chosen from unique start dates alone; never use outcomes or class counts.
    days=sorted({r[0].date() for r in rows})
    if len(days)<10:raise ValueError("insufficient dates")
    b1=dt.datetime.combine(days[int(.6*len(days))],dt.time())
    b2=dt.datetime.combine(days[int(.8*len(days))],dt.time())
    split=[[],[],[]]
    for start,sec,fam in rows:
        i=0 if start<b1 else 1 if start<b2 else 2
        # Prevent a 30-min outcome window in fit/calibration crossing a split boundary.
        if i<2 and start+dt.timedelta(minutes=30)>[b1,b2][i]:
            qc["purged_boundary"]+=1;continue
        split[i].append((start,sec,fam))
    result={}
    for m in (5,10,15):
        sets=[]
        for block in split:
            selected=[(start,sec,fam,label(sec,fam,m)) for start,sec,fam in block if sec>60*m]
            X=np.array([features(v[0]) for v in selected],dtype=float)
            y=np.array([v[3] for v in selected],dtype=int)
            ambiguous=np.array([v[2]=="is_other_fault" and v[1]<=1800 for v in selected],dtype=bool)
            sets.append((X,y,ambiguous))
        (X0,y0,a0),(X1,y1,a1),(X2,y2,a2)=sets
        model=LogisticRegression(C=1.0,solver="lbfgs",max_iter=1000,random_state=0)
        model.fit(X0,y0)
        if model.n_iter_[0]>=1000:raise ValueError("nonconvergence")
        p1=model.predict_proba(X1)[:,1];p2=model.predict_proba(X2)[:,1];t=thresholds(y1,p1)
        prior=float(y0.mean());c1=np.full(len(y1),prior);c2=np.full(len(y2),prior);ct=thresholds(y1,c1)
        result[str(m)]=dict(fit=dict(n=len(y0),positives=int(y0.sum()),prevalence=prior),
            calibration=metrics(y1,p1,t),threshold=t,test=metrics(y2,p2,t),
            constant_threshold=ct,constant_test=metrics(y2,c2,ct),
            test_excluding_other_fault_in_window=metrics(y2[~a2],p2[~a2],t),
            ambiguous_other_counts=[int(a.sum()) for _,_,a in sets],
            brier_relative_improvement=float(1-brier_score_loss(y2,p2)/brier_score_loss(y2,c2)))
    return dict(status="JIAXING_RETROSPECTIVE_START_CLOCK_BASELINE",source_sha256=SHA,qc=qc,
        unique_start_days=len(days),split_boundaries=[b1.isoformat(),b2.isoformat()],
        split_sizes=[len(v) for v in split],features=["sin_start_time_of_day","cos_start_time_of_day","sin_start_weekday","cos_start_weekday"],
        model="fixed L2 logistic regression C=1",threshold_policy="calibration only empirical FPR <= 10%; ties conservative",
        endpoint="recorded end by minute 30 in three publisher fault families; other fault competing, sensitivity excluded",
        results=result,retrospective_landmark_selection=True,physical_group_disjoint=False,receipt_clock_verified=False,
        prospective_activity_verified=False,healthcar_target_mapping_verified=False,independent_network_verified=False,
        model_promoted=False,scientific_acceptance=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    self_test();z=run()
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print("RECEIPT_JSON="+json.dumps(z,separators=(",",":"),allow_nan=False),flush=True)
