"""Charging A: joint condition-group and disturbance-category holdout."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
PIN='9907a93b1be4d515933a3dfa29d66b723b0e67f87a8913b1bd91d998f7ab4160'
ROOT='HealthCar_Charging/'
F=['current','voltage','current_lag1','current_lag3','current_lag5','current_slope_05s','current_std_06','voltage_delta_05s']
NAMES=['persistence','linear_trend','ridge_delta']
def sha(b):return hashlib.sha256(b).hexdigest()
def snapshots(d):
    d=d.rename(columns={'Time[s]':'Time [s]','AE_CAN_FD::BundleHighVoltageStorage10msNo1::ActualValueCurrentHighVoltageStorage[A]':'HV_Battery_Current [A]','AE_CAN_FD::BundleHighVoltageStorage10msNo1::ActualValueVoltageHighVoltageStorage[V]':'HV_Battery_Voltage [V]'})
    t=pd.to_numeric(d['Time [s]'],errors='coerce');g=pd.DataFrame({'time_s':np.arange(np.ceil(t.min()*10),np.floor(t.max()*10)+1)/10})
    for k,c in [('current','HV_Battery_Current [A]'),('voltage','HV_Battery_Voltage [V]')]:
        a=pd.DataFrame({'t':t,'v':pd.to_numeric(d[c],errors='coerce')}).dropna().sort_values('t');bad=a.groupby('t').v.nunique();a=a.drop_duplicates('t',keep='last');a.loc[a.t.isin(bad[bad>1].index),'v']=np.nan
        b=pd.merge_asof(g[['time_s']],a,left_on='time_s',right_on='t',direction='backward');age=b.time_s-b.t;g[k]=b.v.where(age.ge(0)&age.le(.05)&np.isfinite(b.v));g[k+'_source']=b.t
    return g

def samples(g):
    d=g.copy();ch=np.column_stack([d.current.shift(k) for k in range(5,-1,-1)]);vh=np.column_stack([d.voltage.shift(k) for k in range(5,-1,-1)])
    for k in (1,3,5):d[f'current_lag{k}']=d.current.shift(k)
    d['current_slope_05s']=(d.current-d.current_lag5)/.5;d['current_std_06']=np.std(ch,axis=1);d['voltage_delta_05s']=d.voltage-d.voltage.shift(5);d['truth']=d.current.shift(-1);d['target_time']=d.time_s.shift(-1);d['target_source']=d.current_source.shift(-1)
    d=d[np.isfinite(ch).all(axis=1)&np.isfinite(vh).all(axis=1)&np.isclose(d.time_s-d.time_s.shift(5),.5,atol=1e-9)&d.truth.notna()&np.isclose(d.target_time-d.time_s,.1,atol=1e-9)].copy()
    if not d.target_source.gt(d.time_s).all():raise ValueError('nonfuture target')
    return d

def split(d,category,fold):
    return [d[(d.fold==k)&(d.category.eq(category) if k==fold else d.category.ne(category))] for k in ((fold+3)%4,(fold+1)%4,(fold+2)%4,fold)]
def macro(d,p):return float(pd.Series(abs(d.truth.to_numpy()-np.asarray(p)),index=d.trial_id).groupby(level=0).mean().mean())
def predict(d,model):return {'persistence':d.current.to_numpy(),'linear_trend':(d.current+.1*d.current_slope_05s).to_numpy(),'ridge_delta':d.current.to_numpy()+model.predict(d[F].to_numpy())}
def q90(e):return float(np.sort(e)[min(len(e),int(np.ceil((len(e)+1)*.9)))-1])
def evaluate(path):
    with Path(path).open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=PIN:raise ValueError('archive digest')
    with zipfile.ZipFile(path) as z:
        proto=json.loads(z.read(ROOT+'monitoring_protocol.json'));assert proto['features']==F
        mb=z.read(ROOT+'results/frozen_condition_groups.csv');assert sha(mb)==proto['roles_manifest_sha256'];meta=pd.read_csv(io.BytesIO(mb));assert len(meta)==238 and meta.groupby('condition_group').fold.nunique().eq(1).all() and meta.core_fingerprint.is_unique
        manifest=json.loads(z.read(ROOT+'data/source_manifest.json'));raw=None
        for x in manifest:
            b=z.read(ROOT+'data/source/'+x['name']);assert sha(b)==x['sha256']
            if x['name'].startswith('High-resolution'):raw=b
        ref=pd.read_csv(z.open(ROOT+'results/monitoring/test_metrics.csv'));frames=[];prefix_checks=0
        with zipfile.ZipFile(io.BytesIO(raw)) as src:
            for r in meta.itertuples():
                b=src.read(r.path.removeprefix('data/raw/'));assert sha(b)==r.sha256;d=pd.read_csv(io.BytesIO(b),encoding=r.encoding);assert len(d)==r.rows
                g=snapshots(d);s=samples(g);assert len(s)>0
                cut=g.time_s.iloc[len(g)//2];changed=g.copy();changed.loc[changed.time_s>cut,'current']+=100;alt=samples(changed);np.testing.assert_allclose(s.loc[s.time_s<cut,F],alt.loc[alt.time_s<cut,F],rtol=0,atol=1e-12);prefix_checks+=1
                s['trial_id']=r.trial_id;s['category']=r.category;s['fold']=r.fold;s['condition_group']=r.condition_group;frames.append(s)
        d=pd.concat(frames,ignore_index=True);assert len(d)==200727
        for fold,g in d.groupby('fold'):
            r=ref[(ref.fold==fold)&(ref.model=='persistence')].iloc[0];assert len(g)==r.n;np.testing.assert_allclose(macro(g,g.current),r.macro_trial_mae_a,rtol=0,atol=1e-12)
    print('Raw rebuild and persistence references verified',len(d),flush=True)
    rows=[];preds=[]
    for category in sorted(d.category.unique()):
        for fold in range(4):
            tr,va,ca,te=split(d,category,fold)
            if te.empty:continue
            roles=[set(g.condition_group) for g in (tr,va,ca,te)];assert all(len(g)>0 for g in (tr,va,ca,te)) and all(not(a&b) for i,a in enumerate(roles) for b in roles[i+1:])
            model=make_pipeline(StandardScaler(),Ridge(alpha=10)).fit(tr[F].to_numpy(),(tr.truth-tr.current).to_numpy());pv=predict(va,model);pc=predict(ca,model);pt=predict(te,model);scores={n:macro(va,pv[n]) for n in NAMES};best=min(NAMES,key=scores.get);chosen=best if scores[best]<=.95*scores['persistence'] else 'persistence'
            for n in NAMES:
                p=pt[n];err=abs(te.truth.to_numpy()-p);q=q90(abs(ca.truth.to_numpy()-pc[n]));rows.append(dict(category=category,fold=fold,model=n,selected=n==chosen,n=len(te),trials=te.trial_id.nunique(),selection_mae=scores[n],macro_mae=macro(te,p),pooled_mae=float(err.mean()),rmse=float(np.sqrt(np.mean(err**2))),coverage=float(np.mean(err<=q+1e-12)),width=2*q))
                if n in (chosen,'persistence'):
                    f=te[['trial_id','category','fold','target_time']].copy();f['error']=err;f['covered']=err<=q+1e-12;f['width']=2*q;f['selected']=n==chosen;f['baseline']=n=='persistence';preds.append(f)
        print(category,flush=True)
    f=pd.concat(preds);summary={}
    for name,key in [('selected','selected'),('persistence','baseline')]:
        g=f[f[key]];assert len(g)==len(d) and not g.duplicated(['trial_id','target_time']).any();summary[name]=dict(n=len(g),trials=g.trial_id.nunique(),macro_mae=float(g.groupby('trial_id').error.mean().mean()),pooled_mae=float(g.error.mean()),rmse=float(np.sqrt((g.error**2).mean())),coverage=float(g.covered.mean()),width=float(g.width.mean()))
    return dict(archive_sha256=PIN,scope='retrospective_category_holdout_released_csv',independent_ev_validation=False,model_promotion=False,source_trials=len(meta),prefix_checks=prefix_checks,partitions=len(rows)//3,rows=rows,summary=summary)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive');p.add_argument('--output',required=True);a=p.parse_args();r=evaluate(a.archive);Path(a.output).write_text(json.dumps(r,indent=2,allow_nan=False)+'\n');print(json.dumps(r['summary'],indent=2))
