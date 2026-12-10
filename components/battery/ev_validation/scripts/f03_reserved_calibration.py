"""F03 development-only old-feature experiment with final calibration reserved first.

No raw response features, no independent cohort, no promotion. Historical outer
roles are immutable. Brand2 uses a fixed logistic baseline because nested
calibration with the original minimum sizes is infeasible.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from develop_profiles_v7 import roles,cut,metrics,SEED
from develop_profiles_v9 import rank_candidates

ROOT=Path(__file__).resolve().parents[1]
ROLE_PATH='reports/experiments/20261105_feature_augmentation_v11/roles.csv'
ROLE_BLOB='664da45e0e1b787b2b9841d6c14686dcc2ad7dd1'
METHODS=('old__logistic','old__et')

def require(ok,message):
    if not ok:raise ValueError(message)

def estimator(name):
    if name=='old__logistic':
        return make_pipeline(StandardScaler(),LogisticRegression(C=.1,class_weight='balanced',max_iter=5000,random_state=20261105))
    if name=='old__et':
        return ExtraTreesClassifier(n_estimators=300,min_samples_leaf=2,max_features=.5,class_weight='balanced',random_state=20261105,n_jobs=1)
    raise ValueError('unregistered candidate')

def partition(frames,universe):
    seen=set()
    for frame in frames:
        ids=set(frame.car);require(len(ids)==len(frame) and not seen&ids,'role overlap');seen|=ids
    require(seen==set(universe),'role inventory')

def plan(d,rr,source,fold):
    outer=rr[(rr.source==source)&(rr.fold==fold)&(rr.inner==-1)]
    require(set(outer.role)=={'fit','calibration','outer_development'},'outer roles')
    require(len(outer)==len(d) and outer.car.is_unique and set(outer.car)==set(d.car),'outer inventory')
    label=d.set_index('car').label
    require(np.array_equal(outer.label.to_numpy(),label.loc[outer.car].to_numpy()),'role labels')
    groups={k:d[d.car.isin(outer[outer.role==k].car)].copy() for k in ('fit','calibration','outer_development')}
    fit,cal,test=groups['fit'],groups['calibration'],groups['outer_development']
    partition([fit,cal,test],d.car)
    require(len(cal)>=9 and cal.label.eq(0).all() and fit.label.nunique()==2 and test.label.nunique()==2,'outer class support')
    inner=[]
    if source!='brand2':
        for i,(a,b) in enumerate(StratifiedKFold(3,shuffle=True,random_state=SEED+fold).split(fit,fit.label)):
            it,ic=roles(fit.iloc[a],SEED+100*fold+i);iv=fit.iloc[b]
            partition([it,ic,iv],fit.car)
            require(len(ic)>=9 and ic.label.eq(0).all() and it.label.eq(0).sum()>=4 and it.label.nunique()==2 and iv.label.nunique()==2,'inner class support')
            require(not(set(cal.car)|set(test.car))&(set(it.car)|set(ic.car)|set(iv.car)),'reserved object used in selection')
            inner.append((it,ic,iv))
    return fit,cal,test,inner

def run(root=ROOT):
    freeze=json.loads((root/'protocols/feature_augmentation_v11_freeze.json').read_text())
    inputs=['data/processed/vehicle_feature_names.json']+[f'data/processed/{s}_vehicle_features.csv' for s in ('brand1','brand2','brand3')]
    for name in inputs:
        require(hashlib.sha256((root/name).read_bytes()).hexdigest()==freeze['hashes'][name],'feature hash '+name)
    raw=(root/ROLE_PATH).read_bytes()
    require(hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==ROLE_BLOB,'role blob mismatch')
    rr=pd.read_csv(root/ROLE_PATH)
    names=json.loads((root/inputs[0]).read_text())
    require(len(names)==len(set(names))==324 and not set(names)&{'car','label','source','timestamp','mileage','snippets_sampled','snippets_available'},'feature contract')
    result=[];details=[]
    for source in ('brand1','brand2','brand3'):
        d=pd.read_csv(root/f'data/processed/{source}_vehicle_features.csv').sort_values('car').reset_index(drop=True)
        require(d.car.is_unique and set(d.label)=={0,1} and np.isfinite(d[names].to_numpy()).all(),'feature inventory')
        predicted=[]
        for fold in range(5):
            fit,cal,test,inner=plan(d,rr,source,fold)
            local=[]
            for i,(it,ic,iv) in enumerate(inner):
                for method in METHODS:
                    model=estimator(method).fit(it[names],it.label)
                    cs=model.predict_proba(ic[names])[:,1];vs=model.predict_proba(iv[names])[:,1];threshold=cut(cs)
                    local.extend(dict(inner=i,method=method,label=int(y),score=float(s),predicted_anomaly=int(s>threshold)) for y,s in zip(iv.label,vs))
            winner=rank_candidates(pd.DataFrame(local)).iloc[0].method if inner else 'old__logistic'
            model=estimator(winner).fit(fit[names],fit.label)
            cs=model.predict_proba(cal[names])[:,1];ts=model.predict_proba(test[names])[:,1];threshold=cut(cs)
            require(np.isfinite(threshold),'unsupported calibration')
            predicted.extend(dict(car=int(c),label=int(y),score=float(1-(1+np.sum(cs>=s))/(len(cs)+1)),predicted_anomaly=int(s>threshold)) for c,y,s in zip(test.car,test.label,ts))
            details.append(dict(source=source,fold=fold,fit=len(fit),fit_normal=int(fit.label.eq(0).sum()),calibration=len(cal),test=len(test),inner_partitions=len(inner),selected=winner,reserved_calibration_overlap=0))
        p=pd.DataFrame(predicted);require(len(p)==len(d) and p.car.is_unique and set(p.car)==set(d.car),'outer prediction inventory')
        m=metrics(p.label,p.score,p.predicted_anomaly);m.update(source=source,selection='fixed_logistic_no_inner_selection' if source=='brand2' else 'reserved_calibration_nested_two_candidates',development_gate=bool(m['auc']>=.75 and m['recall']>=.7 and m['fpr']<=.1 and m['AP']>m['prevalence']));result.append(m)
    return dict(status='DEVELOPMENT_ONLY',source_evs=347,representation='324 retained old features only',independent_final_test=False,full_battery_ev_validation_passed=False,production_enabled=False,final_integration_ready=False,outer_folds=15,inner_partitions=sum(x['inner_partitions'] for x in details),results=result,folds=details,scope='All 347 exposed IDs; no new source extraction, no response-feature experiment, no deployment or scientific promotion')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args();require(not a.output.exists(),'refuse overwrite');r=run()
    with a.output.open('x',encoding='utf8') as f:json.dump(r,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps(r,indent=2,allow_nan=False))
