"""Fixed nonlinear exploratory Jiaxing history comparison; reused test, no promotion."""
import argparse, collections, datetime as dt, json, math
from pathlib import Path
import numpy as np
from lightgbm import LGBMClassifier
from sklearn.metrics import brier_score_loss
from audit_jiaxing_post_history import load,historical,B1,B2,LAG
from audit_jiaxing_start_clock_baseline import SHA,TECH,features,label,thresholds,metrics

WINDOWS=(1,7,14,30,90)
KINDS=("is_nonsystem_fault","is_system_issue","is_EV_fault")
EPOCH=dt.datetime(1970,1,1)
def clock(t):
    return (t-EPOCH).total_seconds()

def expanded(rows):
    # Each post gets prefix sums over end-time-sorted completed records.
    posts=collections.defaultdict(list)
    for start,end,fam,post in rows:
        if post:
            posts[post].append((clock(end),int(fam in TECH),*(int(fam==k) for k in KINDS),
                               min(1440,(end-start).total_seconds()/60)))
    tables={}
    for post,records in posts.items():
        a=np.asarray(sorted(records,key=lambda v:v[0]),dtype=float)
        tables[post]=(a[:,0],np.vstack([np.zeros(5),np.cumsum(a[:,1:],axis=0)]))
    out=np.zeros((len(rows),15+3+2+3+3),dtype=float)
    for i,(start,end,fam,post) in enumerate(rows):
        cutoff=clock(start-LAG)
        t,p=tables.get(post,(np.empty(0),np.zeros((1,5))))
        hi=int(np.searchsorted(t,cutoff,side="left"))
        if hi and t[hi-1]>=cutoff:raise ValueError("future history")
        v=[];rates=[]
        for days in WINDOWS:
            lo=int(np.searchsorted(t,cutoff-days*86400,side="left"))
            n=hi-lo;delta=p[hi]-p[lo]
            rate=(delta[0]+1)/(n+10);rates.append(rate)
            v.extend([math.log1p(n),rate,delta[4]/max(1,n)])
        lo=int(np.searchsorted(t,cutoff-30*86400,side="left"))
        n=hi-lo;d=p[hi]-p[lo]
        v.extend([(d[k]+1)/(n+10) for k in (1,2,3)])
        v.extend([rates[1]-rates[3],rates[2]-rates[4]])
        for count in (3,5,10):
            k=max(0,hi-count);total=hi-k
            v.append((p[hi,0]-p[k,0]+1)/(total+10))
        v.extend([math.log1p(hi), (p[hi,0]+1)/(hi+10),int(hi==0)])
        out[i]=v
    return out

def self_test():
    t=dt.datetime(2020,1,10);D=dt.timedelta(days=1)
    rows=[(t-3*D,t-2*D,"is_EV_fault","A"),(t-2*D,t-D,"is_EV_fault","A"),
          (t,t+D,"is_full_charge","A"),(t,t+D,"is_EV_fault","B")]
    x=expanded(rows)
    assert x.shape==(4,26)
    assert x[2,-3]==math.log1p(1) and x[2,-2]==2/11
    assert x[3,-1]==1
    changed=list(rows);changed[2]=(t,t+D,"is_EV_fault","A")
    np.testing.assert_array_equal(expanded(changed)[2],x[2])
    assert x[0,-1]==1 and x[1,-1]==1
    print("expanded history guards passed",flush=True)
def run():
    rows,qc=load();h,hqc=historical(rows);ex=expanded(rows)
    x=np.asarray([features(r[0])+h[i] for i,r in enumerate(rows)])
    x=np.column_stack((x,ex))
    split=[[],[],[]]
    for i,(start,end,fam,post) in enumerate(rows):
        k=0 if start<B1 else 1 if start<B2 else 2
        if k<2 and start+dt.timedelta(minutes=30)>[B1,B2][k]:
            qc["purged_boundary"]+=1;continue
        split[k].append(i)
    if [len(v) for v in split]!=[218961,95335,126757]:raise ValueError("split parity")
    result={}
    for m in (5,10,15):
        blocks=[]
        for ids in split:
            ix=np.array([i for i in ids if (rows[i][1]-rows[i][0]).total_seconds()>60*m],dtype=int)
            y=np.array([label((rows[i][1]-rows[i][0]).total_seconds(),rows[i][2],m) for i in ix],dtype=int)
            blocks.append((x[ix],y))
        (x0,y0),(x1,y1),(x2,y2)=blocks
        if (len(y2),int(y2.sum()))!={5:(104970,3634),10:(98787,2646),15:(91811,1983)}[m]:raise ValueError("cohort parity")
        d={}
        for name,n in (("lgbm_original_history",10),("lgbm_expanded_history",36)):
            model=LGBMClassifier(n_estimators=200,learning_rate=.05,num_leaves=15,min_child_samples=200,
                max_depth=5,reg_lambda=1.,random_state=0,n_jobs=2,verbosity=-1,deterministic=True,force_col_wise=True)
            model.fit(x0[:,:n],y0)
            p1=model.predict_proba(x1[:,:n])[:,1];p2=model.predict_proba(x2[:,:n])[:,1]
            cut=thresholds(y1,p1);prior=np.full(len(y2),y0.mean())
            d[name]=dict(features=n,threshold=cut,calibration=metrics(y1,p1,cut),test=metrics(y2,p2,cut),
                brier_relative_improvement_vs_prior=float(1-brier_score_loss(y2,p2)/brier_score_loss(y2,prior)))
        result[str(m)]=d
    return dict(status="JIAXING_EXPLORATORY_FIXED_LIGHTGBM",source_sha256=SHA,qc=qc,history_qc=hqc,
      split_sizes=[len(v) for v in split],assumed_reporting_lag_hours=24,windows_days=list(WINDOWS),
      fixed_model="200 trees, learning_rate .05, max_depth 5, num_leaves 15, min_child_samples 200, L2 1",
      expanded_features="five windows: count, smoothed fault rate, mean completed duration; three family rates at 30d; two rate contrasts; last 3/5/10 fault rates; lifetime count/rate and cold flag",
      previous_holdout_exposed=True,receipt_clock_verified=False,physical_post_identity_verified=False,
      prospective_activity_verified=False,healthcar_target_mapping_verified=False,independent_network_verified=False,
      model_promoted=False,scientific_acceptance=False,results=result)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    self_test();z=run()
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print("RECEIPT_JSON="+json.dumps(z,separators=(",",":"),allow_nan=False),flush=True)
