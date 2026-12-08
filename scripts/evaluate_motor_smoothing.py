"""Retrospective PRONOSTIA 300s baseline comparison on original outer roles."""
import argparse, hashlib, json, math, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

PIN = 'd9a4a245bc387fdee7f8dbf9de8e7354742e22177b025b70e79e974dfdd44472'
ROOT = 'HealthCar_Motor/'
CANDIDATES = ('persistence', 'mean6', 'median6', 'damped_trend')
HORIZON = 300


def features(g):
    g = g.sort_values('elapsed_s').copy()
    t = g.elapsed_s.to_numpy(float)
    x = g.horizontal_centered_rms.to_numpy(float)
    if not np.isfinite(t).all() or not np.isfinite(x).all() or (x <= 0).any() or (np.diff(t) <= 0).any():
        raise ValueError('invalid history')
    y = pd.Series(np.log1p(x))
    good = pd.Series(np.r_[False, np.isclose(np.diff(t), 10, atol=.01, rtol=0)]).rolling(5).sum().eq(5)
    return pd.DataFrame({'elapsed_s': t, 'persistence': y, 'mean6': y.rolling(6).mean(),
                         'median6': y.rolling(6).median(), 'damped_trend': (y+.1*HORIZON*(y-y.shift(5))/50).clip(lower=0),
                         'valid':good})


def radius(errors):
    a = np.sort(np.asarray(errors,float)); k=math.ceil(.9*(len(a)+1))
    if len(a)<1 or k>len(a) or not np.isfinite(a).all() or (a<0).any():
        raise ValueError('invalid calibration residuals')
    return float(a[k-1])


def evaluate(path):
    path=Path(path)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=PIN: raise ValueError('archive hash mismatch')
    with zipfile.ZipFile(path) as z:
        raw=pd.read_csv(z.open(ROOT+'results/full_ingestion/pronostia_features.csv'))
        old=pd.read_csv(z.open(ROOT+'results/models/B_causal_samples.csv'))
        comp=pd.read_csv(z.open(ROOT+'results/models/B_model_comparison.csv'))
        roles=json.loads(z.read(ROOT+'results/motor_task_cards.json'))[1]['split']
    if len(raw)!=7532 or len(old)!=7315 or old.duplicated(['bearing_id','elapsed_s']).any(): raise ValueError('inventory mismatch')
    data={}; checks=0
    for bearing,g in raw.groupby('bearing_id'):
        g=g.sort_values('elapsed_s'); f=features(g); f=f[f.valid].set_index('elapsed_s')
        s=old[old.bearing_id==bearing].sort_values('elapsed_s').copy()
        target=pd.Series(np.log1p(g.horizontal_centered_rms.to_numpy()),index=g.elapsed_s)
        np.testing.assert_allclose(s.target_time_s-s.elapsed_s,HORIZON,rtol=0,atol=0)
        np.testing.assert_allclose(s.target_log_rms,s.target_time_s.map(target),rtol=0,atol=1e-12)
        s=s.join(f[list(CANDIDATES)],on='elapsed_s'); assert s[list(CANDIDATES)].notna().all().all()
        np.testing.assert_allclose(s.persistence,s.now_log_rms,rtol=0,atol=1e-12)
        for cutoff in (s.elapsed_s.iloc[len(s)//3],s.elapsed_s.iloc[2*len(s)//3]):
            changed=g.copy(); changed.loc[changed.elapsed_s>cutoff,'horizontal_centered_rms']*=2
            prefix=features(changed).set_index('elapsed_s').loc[s.loc[s.elapsed_s<=cutoff,'elapsed_s'],list(CANDIDATES)]
            np.testing.assert_allclose(prefix,s.loc[s.elapsed_s<=cutoff,list(CANDIDATES)],rtol=0,atol=1e-12); checks+=1
        data[bearing]=s
    rows=[]
    for fold,role in enumerate(roles,1):
        groups=list(map(set,role.values())); assert sum(map(len,groups))==len(set.union(*groups))==len(data)
        tune=pd.concat([data[k] for k in role['tuning']]); cal=pd.concat([data[k] for k in role['calibration']]); test=pd.concat([data[k] for k in role['test']])
        errors={n:float(abs(tune[n]-tune.target_log_rms).mean()) for n in CANDIDATES}; selected=min(CANDIDATES,key=errors.get)
        for n in CANDIDATES:
            q=radius(abs(cal[n]-cal.target_log_rms)); e=test[n]-test.target_log_rms; lo=(test[n]-q).clip(lower=0); hi=test[n]+q
            row=dict(fold=fold,bearing=role['test'][0],tuning_bearing=role['tuning'][0],calibration_bearing=role['calibration'][0],candidate=n,selected=n==selected,tuning_mae=errors[n],n=len(test),mae=float(abs(e).mean()),rmse=float(np.sqrt((e**2).mean())),coverage=float(((test.target_log_rms>=lo)&(test.target_log_rms<=hi)).mean()),width=float((hi-lo).mean()))
            if n=='persistence':
                prior=comp[(comp.fold==fold)&(comp.model==n)].iloc[0]; np.testing.assert_allclose([row['mae'],row['rmse']],[prior.test_mae_log,prior.test_rmse_log],rtol=0,atol=1e-12)
            rows.append(row)
    f=pd.DataFrame(rows); summaries={}
    for n,g in [(n,f[f.candidate==n]) for n in CANDIDATES]+[('tuning_selected',f[f.selected])]:
        assert len(g)==6 and g.n.sum()==7315
        summaries[n]={k:float(g[k].mean()) for k in ('mae','rmse','coverage','width')}; summaries[n]['min_bearing_coverage']=float(g.coverage.min())
    return dict(archive_sha256=PIN,scope='retrospective_precomputed_laboratory_bearing_features',previously_exposed_bearings=True,independent_ev_validation=False,model_promotion=False,horizon_seconds=HORIZON,prefix_checks=checks,folds=rows,summary=summaries)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive');p.add_argument('--output',required=True);a=p.parse_args();r=evaluate(a.archive);Path(a.output).write_text(json.dumps(r,indent=2,allow_nan=False)+'\n');print(json.dumps(r['summary'],indent=2))
