"""Retrospective station-ID holdout from the digest-pinned raw release."""
import hashlib,io,json,zipfile,argparse
from pathlib import Path
import pandas as pd,numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss,average_precision_score,roc_auc_score
from threadpoolctl import threadpool_limits
PIN='9907a93b1be4d515933a3dfa29d66b723b0e67f87a8913b1bd91d998f7ab4160';ROOT='HealthCar_Charging/';POST='Charging Post ID';CAT=[POST,'Location Information','District Name'];FLAGS=['is_nonsystem_fault','is_system_issue','is_EV_fault'];ALL=['is_full_charge','is_user_stop',*FLAGS,'is_other_fault'];NS=10**9

def holdout(ids):return set(sorted(set(ids),key=lambda x:hashlib.sha256(('healthcar-station-transfer-v1:'+str(x)).encode()).hexdigest())[:int(np.ceil(len(set(ids))*.2))])
def history(t,e,tech,y,delay=0):
    if len(e)==0 or np.any(np.diff(e)<0) or delay<0:raise ValueError('invalid history')
    n=np.searchsorted(e,t-delay*60*NS,side='left');out={}
    for w in (7,30):
        lo=np.minimum(n,np.searchsorted(e,t-w*86400*NS,side='left'));c=n-lo;out[f'log_completed_{w}d']=np.log1p(c)
        for k,v in [('technical',tech),('target30',y)]:
            p=np.r_[0,np.cumsum(v,dtype=np.int64)];out[f'{k}_rate_{w}d']=(p[n]-p[lo]+1)/(c+10)
    out['has_history']=(n>0).astype(int);out['previous_session_technical']=np.where(n>0,tech[np.maximum(n-1,0)],0);out['hours_since_previous_end']=np.where(n>0,np.minimum((t-e[np.maximum(n-1,0)])/3.6e12,720),720)
    return out

def features(d,delay=0):
    x=d.copy();t=x.start;hour=t.dt.hour+t.dt.minute/60+t.dt.second/3600
    for k,v,p in [('hour',hour,24),('weekday',t.dt.dayofweek,7),('month',t.dt.month-1,12)]:x[k+'_sin']=np.sin(2*np.pi*v/p);x[k+'_cos']=np.cos(2*np.pi*v/p)
    for _,g in x.groupby(POST):
        e=g.sort_values(['end','row_id']);h=history(g.start.astype('int64').to_numpy(),e.end.astype('int64').to_numpy(),e.technical_code.to_numpy(),e.target30.to_numpy(),delay)
        for k,v in h.items():x.loc[g.index,k]=v
    return x

def metrics(y,p,th=None):
    y=np.asarray(y);p=np.asarray(p);r=dict(n=len(y),positives=int(y.sum()),brier=float(brier_score_loss(y,p)),ap=float(average_precision_score(y,p)),auc=float(roc_auc_score(y,p)))
    if th is not None:
        f=p>=th;tp=int((f&(y==1)).sum());fp=int((f&(y==0)).sum());fn=int((~f&(y==1)).sum());r.update(alerts=int(f.sum()),alert_fraction=float(f.mean()),tp=tp,fp=fp,fn=fn,precision=tp/max(1,tp+fp),recall=tp/max(1,tp+fn))
    return r

def logit(p):p=np.clip(np.asarray(p),1e-6,1-1e-6);return np.log(p/(1-p)).reshape(-1,1)
def apply(p,c):return c.predict_proba(logit(p))[:,1] if c is not None else p

def evaluate(path):
    with Path(path).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==PIN
    with zipfile.ZipFile(path) as z:
        proto=json.loads(z.read(ROOT+'session_risk_protocol.json'));ref=json.loads(z.read(ROOT+'results/session_risk/summary.json'));m=json.loads(z.read(ROOT+'data/transactions_source/source_manifest.json'));raw=None
        for item in m['files']:
            b=z.read(ROOT+'data/transactions_source/'+item['name']);assert hashlib.sha256(b).hexdigest()==item['sha256']
            if item['name']=='Dataset.zip':raw=b
        with zipfile.ZipFile(io.BytesIO(raw)) as src:d=pd.read_csv(src.open('Dataset/Charging_Data.csv'),encoding='gb18030',usecols=['Start Time','End Time',*CAT,*ALL,'is_abnormal'])
        d['row_id']=np.arange(len(d));assert len(d)==441077 and d[ALL].sum(axis=1).eq(1).all() and d.is_abnormal.eq(d[FLAGS+['is_other_fault']].max(axis=1)).all()
        for c in CAT:d[c]=d[c].astype(str).str.strip()
        for c,k in [('Start Time','start'),('End Time','end')]:d[k]=pd.to_datetime(d[c].str.strip(),errors='coerce')
        d['duration_s']=(d.end-d.start).dt.total_seconds();d['technical_code']=d[FLAGS].max(axis=1);d['target30']=(d.technical_code.eq(1)&d.duration_s.gt(0)&d.duration_s.le(1800)).astype(int);d=d[d.duration_s.gt(0)].sort_values(['start','row_id']).reset_index(drop=True);assert len(d)==441072 and d[POST].nunique()==92
        d['label_available']=pd.concat([d.end,d.start+pd.Timedelta(minutes=30)],axis=1).min(axis=1);d['role']='excluded'
        for role,lo,hi in [('train','2019-12-31','2021-01-01'),('selection','2021-01-01','2021-04-01'),('calibration','2021-04-01','2021-07-01'),('test','2021-07-01','2022-01-01')]:
            lo,hi=pd.Timestamp(lo),pd.Timestamp(hi);d.loc[d.start.ge(lo)&d.start.lt(hi)&d.label_available.lt(hi)&(d.start+pd.Timedelta(minutes=30)).le(d.end.max()),'role']=role
        old=[]
        with z.open(ROOT+'results/session_risk/healthcar_session_risk_results.jsonl') as f:
            for line in f:
                r=json.loads(line);assert r['observed'] is None and r['horizon']==30;old.append((int(r['source_id'].split('row_')[1]),r['estimate'],r['notification'],r['asset_id'],r['as_of'],r['history_latest_end']))
        o=pd.DataFrame(old,columns=['row_id','p','flag','asset','asof','latest']).set_index('row_id');a=d.set_index('row_id').loc[o.index];assert len(o)==155841 and o.index.is_unique and a.role.eq('test').all() and (o.asset=='CN_figshare28182251_post_'+a[POST]).all() and (pd.to_datetime(o['asof'])==a.start).all();assert (o.flag==(o.p>=ref['alert']['threshold'])).all();latest=pd.to_datetime(o.latest);assert (latest.isna()|latest.lt(a.start)).all()
        original=metrics(a.target30,o.p,ref['alert']['threshold']);np.testing.assert_allclose([original[k] for k in ('brier','ap','auc')],[ref['test'][k] for k in ('brier','average_precision','roc_auc')],rtol=0,atol=1e-12);assert [original[k] for k in ('tp','fp','fn')]==[7548,7237,10306]
    print('original export verified',flush=True)
    hold=holdout(d[POST]);num=proto['numeric_features'];cols=num+CAT;x=features(d);roles={k:x[(x.role==k)&(~x[POST].isin(hold) if k!='test' else x[POST].isin(hold))] for k in ('train','selection','calibration','test')};tr,va,ca,te=(roles[k] for k in ('train','selection','calibration','test'));assert all(not set(a[POST])&hold for a in (tr,va,ca)) and set(te[POST])==hold and tr.label_available.max()<va.start.min() and va.label_available.max()<ca.start.min() and ca.label_available.max()<te.start.min()
    model=make_pipeline(ColumnTransformer([('num',StandardScaler(),num),('cat',OneHotEncoder(handle_unknown='ignore'),CAT)]),LogisticRegression(C=1,max_iter=400));prev=float(tr.target30.mean())
    def raw(a):return {'train_prevalence':np.full(len(a),prev),'causal_charger_history30':a.target30_rate_30d.to_numpy(),'logistic':model.predict_proba(a[cols])[:,1]}
    with threadpool_limits(limits=2):
        model.fit(tr[cols],tr.target30);v=raw(va);c=raw(ca);t=raw(te);scores={k:float(brier_score_loss(va.target30,p)) for k,p in v.items()};baseline=min(list(scores)[:2],key=scores.get);selected='logistic' if scores['logistic']<=.95*scores[baseline] else baseline
        midpoint=ca.start.iloc[len(ca)//2];first=(ca.start<midpoint)&(ca.label_available<midpoint);second=ca.start.ge(midpoint);cal={}
        for k,p in c.items():
            early=LogisticRegression(C=1,max_iter=400).fit(logit(p[first]),ca.target30[first]);accept=brier_score_loss(ca.target30[second],apply(p[second],early))<brier_score_loss(ca.target30[second],p[second]);cal[k]=LogisticRegression(C=1,max_iter=400).fit(logit(p),ca.target30) if accept else None
        cp=apply(c[selected],cal[selected]);y=ca.target30.to_numpy();opts=[(0.,0.,-1.000001)]
        for q in np.linspace(.9,1,101):
            th=float(np.nextafter(np.quantile(cp,q),np.inf));f=cp>=th;tp=int((f&(y==1)).sum());n=int(f.sum())
            if f.mean()<=.1000000001:opts.append((2*tp/max(1,n+int(y.sum())),-float(f.mean()),-th))
        threshold=-max(opts)[2];results={k:metrics(te.target30,apply(p,cal[k]),threshold if k==selected else None) for k,p in t.items()};xd=features(d,30);td=xd.loc[te.index];delay=metrics(te.target30,apply(raw(td)[selected],cal[selected]),threshold);pred=apply(t[selected],cal[selected]);station=[dict(post=post,n=len(g),positives=int(g.target30.sum()),brier=float(brier_score_loss(g.target30,g.p))) for post,g in te.assign(p=pred).groupby(POST)]
    return dict(archive_sha256=PIN,scope='retrospective_unseen_post_identifier_future_sessions_same_release',model_promotion=False,independent_physical_ev_validation=False,holdout_posts=sorted(hold),roles={k:dict(n=len(a),positives=int(a.target30.sum()),posts=int(a[POST].nunique())) for k,a in roles.items()},original=original,selection_brier=scores,selected=selected,baseline=baseline,threshold=threshold,calibration_alert_fraction=float((cp>=threshold).mean()),test=results,delayed_30min=delay,station=station)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive');p.add_argument('--output',required=True);a=p.parse_args();r=evaluate(a.archive);Path(a.output).write_text(json.dumps(r,indent=2,allow_nan=False)+'\n');print(json.dumps(r,indent=2))
