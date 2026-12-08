"""Retrospective context-conditioned intervals, pinned IGBT archive and original folds."""
import argparse, hashlib, json, sys, tempfile, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
PIN='5ce8d955989ac46a08ed3b327e4fbb63740da5de5a9176647bb3b35293787343'
ROOT='HealthCar_Inverter/'
KEY=['device_id','session_id','epoch','capture_index']
CTX=['setting_supplyVoltage','setting_gateVoltage','setting_highTemp','setting_switchingFrequency','setting_dutyCycle']
MIN_CAL=20

def recent_change(a):
    """Compare current and previous observed configuration, same session and <=60s."""
    a=a.sort_values(KEY).copy(); g=a.groupby(['device_id','session_id'],sort=False)
    gap=a.epoch-g.epoch.shift(1); known=gap.gt(0)&gap.le(60)
    changed=a[CTX].ne(g[CTX].shift(1)).any(axis=1)
    a['context']=np.where(~known,'unknown',np.where(changed,'changed','stable'))
    return a

def radii(cal,err,test):
    err=np.asarray(err,float)
    if len(cal)!=len(err) or not len(err) or not np.isfinite(err).all():raise ValueError('invalid calibration')
    q=float(np.quantile(abs(err),.9,method='higher')); groups={}
    for label in ('changed','stable'):
        e=err[cal.context.to_numpy()==label]
        if len(e)>=MIN_CAL:groups[label]=float(np.quantile(abs(e),.9,method='higher'))
    return q,groups,np.array([groups.get(x,q) for x in test.context])

def evaluate(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=PIN:raise ValueError('archive digest mismatch')
    with tempfile.TemporaryDirectory() as td,zipfile.ZipFile(path) as z:
        for name in ('scripts/train_inverter_models.py','scripts/prepare_inverter_tasks.py'):
            p=Path(td)/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(ROOT+name))
        (Path(td)/"results/models").mkdir(parents=True)
        sys.path.insert(0,str(Path(td)/'scripts'))
        try:import train_inverter_models as m
        finally:sys.path.pop(0)
        read=lambda n:pd.read_csv(z.open(ROOT+'results/'+n))
        a=read('modeling_cohort.csv');f=read('B_causal_features.csv');t=read('B_future_targets.csv');prior=read('models/heldout_predictions.csv');replay=read('models/replay.csv');sel=read('models/model_selection.csv');cards=json.loads(z.read(ROOT+'results/inverter_task_cards.json'))
        pol=read('models/episode_policy_tuning.csv'); a=recent_change(a);b=f.merge(t,on=KEY,validate='one_to_one').merge(a[KEY+['context']],on=KEY,validate='one_to_one')
        if len(a)!=622 or len(b)!=526 or len(prior)!=1148 or prior.duplicated(['task']+KEY).any():raise ValueError('inventory mismatch')
        checks=0;rows=[];burden=[]
        for _,d in a.groupby('device_id'):
            d=d.sort_values(KEY);cut=d.epoch.median();alter=d.copy();alter.loc[alter.epoch>cut,CTX[0]]+=100
            np.testing.assert_array_equal(recent_change(alter).loc[d.epoch<=cut,'context'],d.loc[d.epoch<=cut,'context']);checks+=1
        for role in cards['outer_device_roles']:
            fold=role['fold'];assert len({role[k] for k in ('fit','tuning','calibration','test')})==4
            for task,data,target in [('A',a,'vce_on_median'),('B',b,'target_vce_on')]:
                train=data[data.device_id.isin([role['fit'],role['tuning']])];cal=data[data.device_id==role['calibration']];test=data[data.device_id==role['test']].copy()
                # Preserve original fit+tuning order, not source order.
                train=pd.concat([train[train.device_id==role[k]] for k in ('fit','tuning')],ignore_index=True)
                name=sel[(sel.fold==fold)&(sel.task==task)].selected.item();model=m.make_models(task,train,cards[task]['inputs'],target)[name]
                pred=m.predict(model,test);q,groups,condition=radii(cal,cal[target]-m.predict(model,cal),test);err=test[target].to_numpy()-pred
                ref=prior[(prior.task==task)&(prior.fold==fold)].set_index(KEY).loc[pd.MultiIndex.from_frame(test[KEY])]
                for x,y in [(pred,ref.estimate),(test[target],ref.observed),(pred-q,ref.lower),(pred+q,ref.upper)]:np.testing.assert_allclose(x,y,rtol=0,atol=1e-8)
                for policy,r in [('fixed',np.full(len(test),q)),('context',condition)]:
                    covered=abs(err)<=r
                    rows.append(dict(task=task,fold=fold,device=role['test'],policy=policy,n=len(test),mae=float(abs(err).mean()),rmse=float(np.sqrt(np.mean(err**2))),coverage=float(covered.mean()),width=float((2*r).mean()),groups=groups,cal_counts={k:int(v) for k,v in cal.context.value_counts().items()},by_context=[dict(context=k,n=int(mask.sum()),coverage=float(covered[mask].mean()),width=float((2*r[mask]).mean())) for k in ('unknown','changed','stable') if (mask:=test.context.to_numpy()==k).any()]))
                    if task=='A':
                        rule=pol[(pol.fold==fold)&pol.chosen].policy.item();ep=m.EpisodePolicy(rule);flags=abs(err)>r;d=test.assign(flag=flags).sort_values(['session_id','epoch']);notices=[ep.step(x,x['flag'])['notification'] for x in d.to_dict('records')]
                        if policy=='fixed':
                            old=replay[(replay.task=='A')&(replay.fold==fold)].set_index(KEY).loc[pd.MultiIndex.from_frame(d[KEY])];np.testing.assert_array_equal(notices,old.notification)
                        duration=sum(g.epoch.max()-g.epoch.min() for _,g in d.groupby('session_id'));burden.append(dict(device=role['test'],policy=policy,notices=int(sum(notices)),rate=float(sum(notices)*3600/duration),review_flags=int(flags.sum())))
        summaries=[]
        for (task,policy),g in pd.DataFrame(rows).groupby(['task','policy']):summaries.append(dict(task=task,policy=policy,n=int(g.n.sum()),**{k:float(g[k].mean()) for k in ('mae','rmse','coverage','width')}))
        return dict(archive_sha256=PIN,scope='retrospective_laboratory_context_interval_comparison',independent_ev_validation=False,model_promotion=False,prefix_checks=checks,rows=rows,summary=summaries,warning_burden=burden)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive');p.add_argument('--output',required=True);args=p.parse_args();r=evaluate(args.archive);Path(args.output).write_text(json.dumps(r,indent=2,allow_nan=False)+'\n');print(json.dumps({'summary':r['summary'],'warning_burden':r['warning_burden']},indent=2))
