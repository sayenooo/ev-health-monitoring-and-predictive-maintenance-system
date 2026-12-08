"""Joint bearing/regime holdout using the digest-pinned original Motor methods."""
import argparse, hashlib, importlib.util, json, tempfile, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix
PIN='d9a4a245bc387fdee7f8dbf9de8e7354742e22177b025b70e79e974dfdd44472'
ROOT='HealthCar_Motor/'
ORDER=['majority','rms_threshold','logistic','svm','random_forest']

def partition(data,roles,regime):
    groups=[set(v) for v in roles.values()]
    if set(roles)!={'fit','tuning','calibration','test'} or sum(map(len,groups))!=len(set.union(*groups)) or set.union(*groups)!=set(data.bearing_id): raise ValueError('invalid bearing partition')
    parts={k:data[data.bearing_id.isin(v)&((data.condition_id==regime) if k=='test' else (data.condition_id!=regime))].copy() for k,v in roles.items()}
    if any(set(d.label)!={0,1} for d in parts.values()): raise ValueError('missing class')
    return parts

def metrics(d,p):
    w=1/d.groupby('bearing_id').bearing_id.transform('size');tn,fp,fn,tp=confusion_matrix(d.label,p,labels=[0,1],sample_weight=w).ravel()
    div=lambda a,b:float(a/b) if b else 0.
    return dict(macro_f1=(div(2*tn,2*tn+fp+fn)+div(2*tp,2*tp+fp+fn))/2,recall=div(tp,tp+fn),fpr=div(fp,fp+tn),tn=float(tn),fp=float(fp),fn=float(fn),tp=float(tp))

def notices(records, prediction):
    """Original 2-of-3 and 60s cooldown per bearing/condition."""
    d=records.copy(); d['flag']=np.asarray(prediction,dtype=bool)
    d['clock']=pd.to_datetime(d.source_datetime,format='%d.%m.%Y %H:%M:%S',errors='raise')
    if d.source_member.duplicated().any(): raise ValueError('duplicate recording')
    out=[]
    for _,g in d.sort_values(['bearing_id','clock','source_member']).groupby(['bearing_id','condition_id']):
        history=[]; previous=None; last=None
        for r in g.itertuples():
            gap=None if previous is None else (r.clock-previous).total_seconds()
            if gap is None or gap<=0 or gap>30: history.clear()
            history.append(r.flag); history=history[-3:]; previous=r.clock
            notice=bool(r.flag and len(history)>=2 and sum(history)>=2 and (last is None or (r.clock-last).total_seconds()>=60))
            if notice: last=r.clock
            out.append(dict(source_member=r.source_member,notice=notice,label=int(r.label)))
    return pd.DataFrame(out)

def evaluate(path, requested=('currents','vibration','fusion')):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=PIN: raise ValueError('archive hash mismatch')
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(path) as z:
        for member in ('scripts/train_motor_models.py','results/motor_task_cards.json'):
            dest=Path(tmp)/member;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(ROOT+member))
        spec=importlib.util.spec_from_file_location('original_motor',Path(tmp)/'scripts/train_motor_models.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        data=pd.read_csv(z.open(ROOT+'results/full_ingestion/paderborn_features.csv'));prior=pd.read_csv(z.open(ROOT+'results/models/A_heldout_replay.csv'))
        regimes=sorted(data.condition_id.unique());allfeat=[x for x in data if x.startswith(('phase_current_','vibration_1_'))];ctx=['nominal_rpm','nominal_torque_nm','nominal_force_n'];branches={'currents':[x for x in allfeat if x.startswith('phase_current_')]+ctx,'vibration':[x for x in allfeat if x.startswith('vibration_1_')]+ctx,'fusion':allfeat+ctx}; branches={k:branches[k] for k in requested}
        if len(data)!=952 or len(regimes)!=4 or data.bearing_id.nunique()!=12 or data.source_member.duplicated().any() or data.member_sha256.duplicated().any() or not np.isfinite(data[allfeat+ctx].to_numpy()).all(): raise ValueError('source inventory mismatch')
        if len(prior)!=2856 or prior.duplicated(['branch','source_member']).any(): raise ValueError('reference inventory mismatch')
        rows=[];preds=[];partitions=0
        for regime in regimes:
            for fold,role in enumerate(m.CARDS[0]['split'],1):
                parts=partition(data,role,regime);partitions+=1
                for branch,feat in branches.items():
                    rms='phase_current_1_centered_rms' if branch=='currents' else 'vibration_1_centered_rms';fit=m.candidates_a(parts['fit'],feat,rms);tune=parts['tuning'];cal=parts['calibration'];test=parts['test']
                    scores={n:m.f1(tune,m.scores_a(v,tune)>=v['default']) for n,v in fit.items()};selected=max(ORDER,key=lambda n:(scores[n],-ORDER.index(n)));baseline=max(ORDER[:3],key=lambda n:(scores[n],-ORDER.index(n)))
                    refit=m.candidates_a(pd.concat([parts['fit'],tune]),feat,rms);ref=prior[(prior.branch==branch)&(prior.fold==fold)&(prior.condition_id==regime)].set_index('source_member').loc[test.source_member];np.testing.assert_array_equal(ref.label,test.label)
                    for n,v in refit.items():
                        q=m.calibrate_a(v,cal);p=(m.scores_a(v,test)>=q).astype(int)
                        rows.append(dict(regime=regime,fold=fold,branch=branch,candidate=n,selected=n==selected,baseline=n==baseline,tuning_f1=scores[n],threshold=q,n=len(test),**metrics(test,p)))
                        if n in (selected,baseline):
                            for i,r in enumerate(test.itertuples()): preds.append(dict(regime=regime,fold=fold,branch=branch,bearing_id=r.bearing_id,source_member=r.source_member,label=int(r.label),source_datetime=r.source_datetime,condition_id=r.condition_id,candidate=n,selected=n==selected,baseline=n==baseline,prediction=int(p[i]),original_prediction=int(ref.prediction.iloc[i]),original_notice=bool(ref.notification.iloc[i])))
                    print(regime,fold,branch,selected,flush=True)
        f=pd.DataFrame(preds);summary=[]
        for branch in branches:
            g=f[(f.branch==branch)&f.selected];b=f[(f.branch==branch)&f.baseline]
            if len(g)!=952 or len(b)!=952 or g.source_member.duplicated().any() or b.source_member.duplicated().any(): raise ValueError('test coverage mismatch')
            for regime in ['ALL']+regimes:
                x=g if regime=='ALL' else g[g.regime==regime];y=b if regime=='ALL' else b[b.regime==regime]
                nx=notices(x,x.prediction); no=notices(x,x.original_prediction); ny=notices(y,y.prediction)
                prior_flags=x.set_index('source_member').loc[no.source_member,'original_notice']
                np.testing.assert_array_equal(no.notice,prior_flags)
                burden=lambda n:dict(notices=int(n.notice.sum()),healthy_label_notices=int((n.notice&(n.label==0)).sum()),damaged_label_notices=int((n.notice&(n.label==1)).sum()))
                summary.append(dict(branch=branch,regime=regime,n=len(x),selected=metrics(x,x.prediction),baseline=metrics(y,y.prediction),original=metrics(x,x.original_prediction),selected_burden=burden(nx),baseline_burden=burden(ny),original_burden=burden(no)))
        return dict(archive_sha256=PIN,scope='retrospective_joint_bearing_and_regime_holdout_warning_burden',independent_ev_validation=False,model_promotion=False,partitions=partitions,rows=rows,summary=summary)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive');p.add_argument('--output',required=True);a=p.parse_args();r=evaluate(a.archive);Path(a.output).write_text(json.dumps(r,indent=2,allow_nan=False)+'\n')
