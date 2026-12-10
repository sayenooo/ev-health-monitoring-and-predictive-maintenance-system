"""Independent audit of retained source tables and group-role manifests; no refit."""
import argparse, hashlib, json, zipfile
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
PINS={'Motor':'d9a4a245bc387fdee7f8dbf9de8e7354742e22177b025b70e79e974dfdd44472','Inverter':'5ce8d955989ac46a08ed3b327e4fbb63740da5de5a9176647bb3b35293787343','Thermal':'6da89f202900fcab9d2d624ae4fcb34155a7d3c1ea70ad189a22c1a0d254e8b4','Charging':'9907a93b1be4d515933a3dfa29d66b723b0e67f87a8913b1bd91d998f7ab4160'}

def require(ok,msg):
    if not ok: raise ValueError(msg)

def partition(roles,universe):
    seen=set()
    for values in roles:
        s=set(values);require(len(s)==len(values) and not seen&s,'duplicate/overlapping role');seen|=s
    require(seen==set(universe),'incomplete role inventory')

def close(a,b,msg):
    require(np.allclose(a,b,rtol=0,atol=1e-10),msg)

class Archive:
    def __init__(self,folder,component):
        paths=list(Path(folder).glob('HealthCar_'+component+'*zip'));require(len(paths)==1,'archive inventory '+component)
        with paths[0].open('rb') as f:require(hashlib.file_digest(f,'sha256').hexdigest()==PINS[component],'archive hash '+component)
        self.z=zipfile.ZipFile(paths[0]);self.root='HealthCar_'+component+'/'
    def csv(self,name):return pd.read_csv(self.z.open(self.root+name))
    def js(self,name):return json.loads(self.z.read(self.root+name))

def motor(a):
    cards=a.js('results/motor_task_cards.json');x=a.csv('results/full_ingestion/paderborn_features.csv');p=a.csv('results/models/A_heldout_replay.csv')
    require(len(x)==952 and x.bearing_id.nunique()==12 and x.source_member.is_unique and x.member_sha256.is_unique,'Motor A source duplicate')
    require(x.groupby('bearing_id').label.nunique().eq(1).all(),'Motor A inconsistent labels')
    require(all(s.startswith(b+'/') for s,b in zip(x.source_member,x.bearing_id)),'Motor A source identity')
    for i,r in enumerate(cards[0]['split'],1):
        partition(list(r.values()),x.bearing_id.unique());expected=set(x[x.bearing_id.isin(r['test'])].source_member)
        for branch in ('currents','vibration','fusion'):
            q=p[(p.fold==i)&(p.branch==branch)];require(q.source_member.is_unique and set(q.source_member)==expected,'Motor A heldout membership')
            j=q.merge(x,on='source_member',suffixes=('_p','_x'),validate='one_to_one');require(all(j[k+'_p'].equals(j[k+'_x']) for k in ['bearing_id','condition_id','source_datetime','label']),'Motor A provenance mismatch')
    require(len(p)==2856 and not p.duplicated(['branch','source_member']).any(),'Motor A test inventory')
    raw=a.csv('results/full_ingestion/pronostia_features.csv');s=a.csv('results/models/B_causal_samples.csv');p=a.csv('results/models/B_heldout_forecasts.csv')
    require(len(raw)==7532 and raw.bearing_id.nunique()==6 and raw.source_blob_sha.is_unique and not raw.duplicated(['bearing_id','elapsed_s']).any(),'Motor B raw identity')
    expected=[]
    for b,g in raw.groupby('bearing_id'):
        g=g.sort_values('elapsed_s').reset_index(drop=True); lookup=g.set_index('elapsed_s');times=g.elapsed_s.to_numpy()
        for i in range(5,len(g)):
            t=times[i]
            if not np.allclose(np.diff(times[i-5:i+1]),10,rtol=0,atol=.01) or t+300 not in lookup.index:continue
            v=g.iloc[i-5:i+1];r=g.iloc[i];f={k:float(r[k]) for k in ['horizontal_centered_rms','vertical_centered_rms','horizontal_kurtosis','vertical_kurtosis','horizontal_crest_factor','vertical_crest_factor','rpm','force_n']}
            f.update(bearing_id=b,elapsed_s=t,target_time_s=t+300,target_log_rms=np.log1p(lookup.loc[t+300,'horizontal_centered_rms']),now_log_rms=np.log1p(r.horizontal_centered_rms))
            for axis in ('horizontal','vertical'):
                y=np.log1p(v[axis+'_centered_rms'].to_numpy());f.update({axis+'_log_rms_lag'+str(l):y[-1-l] for l in (1,3,5)});f[axis+'_log_rms_slope50s']=(y[-1]-y[0])/50;f[axis+'_log_rms_std6']=y.std(ddof=1)
            expected.append(f)
    exp=pd.DataFrame(expected);keys=['bearing_id','elapsed_s'];require(len(exp)==len(s)==7315 and not s.duplicated(keys).any(),'Motor B sample count');j=exp.merge(s,on=keys,suffixes=('_new','_old'),validate='one_to_one');require(len(j)==7315,'Motor B origin mismatch')
    for k in set(exp)-set(keys):close(j[k+'_new'],j[k+'_old'],'Motor B '+k)
    for i,r in enumerate(cards[1]['split'],1):
        partition(list(r.values()),raw.bearing_id.unique());q=p[p.fold==i];e=s[s.bearing_id.isin(r['test'])];require(set(map(tuple,q[keys].to_numpy()))==set(map(tuple,e[keys].to_numpy())) and len(q)==len(e),'Motor B heldout membership')
    require(len(p)==7315 and not p.duplicated(keys).any(),'Motor B heldout inventory');j=p.merge(s,on=keys,suffixes=('_p','_s'),validate='one_to_one');close(j.true_log_rms,j.target_log_rms,'Motor B heldout label');close(j.target_time_s_p,j.target_time_s_s,'Motor B heldout target clock')
    return dict(a_folds=3,a_source_records=952,a_heldout_branch_records=2856,b_folds=6,b_retained_records=7532,b_rebuilt_origins=7315,b_feature_target_columns=len(exp.columns)-len(keys),scope='retained feature tables and source hashes; not raw waveform extraction')

def inverter(a):
    cards=a.js('results/inverter_task_cards.json');raw=a.csv('results/waveform_features.csv');d=a.csv('results/modeling_cohort.csv');f=a.csv('results/B_causal_features.csv');p=a.csv('results/B_future_targets.csv');held=a.csv('results/models/heldout_predictions.csv');settings=a.csv('results/controller_settings.csv');keys=['device_id','session_id','epoch'];inputs=cards['A']['inputs']
    require(len(raw)==694 and len(d)==622 and len(f)==574 and len(p)==526 and not d.duplicated(keys).any(),'IGBT inventory')
    # Reconstruct source QC rather than trust the retained cohort alone.
    r=raw[~raw.session_id.str.contains('check')].copy();r=r[~r.duplicated(keys,keep=False)];r=r[r[inputs+['vce_on_median']].notna().all(axis=1)&r.setting_age_s.between(0,60)&r.switching_capture];require(set(map(tuple,r[keys].to_numpy()))==set(map(tuple,d[keys].to_numpy())),'IGBT QC drift')
    for row in d.to_dict('records'):
        q=settings[(settings.device_id==row['device_id'])&(settings.session_id==row['session_id'])&(settings.epoch<=row['epoch'])]
        require(len(q)>0,'IGBT missing settings');last=q.sort_values('epoch').iloc[-1];require(abs(last.epoch-row['setting_epoch'])<=1e-6,'IGBT latest setting clock');require(0<=row['epoch']-last.epoch<=60,'IGBT stale/future setting')
        for k in inputs:
            if k.startswith('setting_'):close(last[k[8:]],row[k],'IGBT context value')
    features=[];targets=[]
    for (dev,session),g in d.groupby(keys[:2]):
        g=g.sort_values('epoch');records=g.to_dict('records');times=g.epoch.to_numpy()
        for i in range(2,len(records)):
            u,v,w=records[i-2:i+1];t=w['epoch']
            if not (0<v['epoch']-u['epoch']<=60 and 0<t-v['epoch']<=60):continue
            features.append({**{k:w[k] for k in keys+inputs},'vce_now':w['vce_on_median'],'vce_lag1':v['vce_on_median'],'vce_lag2':u['vce_on_median'],'slope_per_s':(w['vce_on_median']-u['vce_on_median'])/(t-u['epoch']),'lag1_epoch':v['epoch'],'lag2_epoch':u['epoch']})
            eligible=np.flatnonzero((times>=t+48)&(times<=t+72))
            if len(eligible):
                j=min(eligible,key=lambda j:(abs(times[j]-t-60),times[j]));targets.append({**{k:w[k] for k in keys},'target_epoch':times[j],'actual_horizon_s':times[j]-t,'target_vce_on':records[j]['vce_on_median']})
    for expected,actual in [(pd.DataFrame(features),f),(pd.DataFrame(targets),p)]:
        j=expected.merge(actual,on=keys,suffixes=('_new','_old'),validate='one_to_one');require(len(j)==len(expected)==len(actual),'IGBT origin mismatch')
        for k in set(expected)-set(keys):close(j[k+'_new'],j[k+'_old'],'IGBT '+k)
    for r in cards['outer_device_roles']:
        partition([[r[k]] for k in ('fit','tuning','calibration','test')],d.device_id.unique())
        for task,table in [('A',d),('B',p)]:
            q=held[(held.fold==r['fold'])&(held.task==task)];e=table[table.device_id==r['test']];require(len(q)==len(e) and set(map(tuple,q[keys].to_numpy()))==set(map(tuple,e[keys].to_numpy())),'IGBT heldout membership')
            j=q.merge(e,on=keys,suffixes=('_p','_s'),validate='one_to_one');close(j.observed,j.vce_on_median if task=='A' else j.target_vce_on,'IGBT heldout label')
    require(len(held)==1148 and not held.duplicated(['task']+keys).any(),'IGBT heldout inventory')
    return dict(folds=4,waveform_feature_rows=694,retained_captures=622,latest_context_checks=622,causal_prefixes=574,target_pairs=526,heldout_rows=1148,scope='retained waveform summaries and controller settings; not raw MAT extraction')

def thermal(a):
    roles=a.js('results/roles_and_calibration.json');metrics=a.csv('results/test_metrics.csv');assets={'CUP2','CUP3','CUP4','CUP5'};totals=Counter();require(len(roles)==16,'Thermal roles')
    require({(r['test_asset'],r['horizon_s']) for r in roles}=={(x,h) for x in assets for h in (10,30,60,120)},'Thermal role inventory')
    for r in roles:
        partition([r['train_assets'],[r['selection_asset']],[r['test_asset']]],assets);s,c=r['selection_sessions'],r['calibration_sessions'];require(len(s)==len(set(s)) and len(c)==len(set(c)) and not set(s)&set(c) and all(x.startswith(r['selection_asset']+'_') for x in s+c),'Thermal session role overlap')
        q=metrics[(metrics.test_asset==r['test_asset'])&(metrics.horizon_s==r['horizon_s'])];require(len(q)==4 and q.n.eq(r['test_n']).all() and q.selected.sum()==1 and q[q.selected].model.iloc[0]==r['selected'],'Thermal metric role drift');totals[str(r['horizon_s'])]+=r['test_n']
    return dict(fold_horizons=16,test_rows_by_horizon=dict(totals),scope='role and metric manifest only; raw timestamp/TTL and samples not reverified')

def charging(a):
    d=a.csv('results/frozen_condition_groups.csv');roles=a.js('results/monitoring/roles_and_calibration.json');require(len(d)==238 and d.trial_id.is_unique and d.sha256.is_unique and d.core_fingerprint.is_unique,'Charging duplicated trial/content');require(d.groupby('condition_group').fold.nunique().eq(1).all(),'Charging condition group crosses fold');require(len(roles)==4 and {r['fold'] for r in roles}==set(range(4)),'Charging fold inventory')
    for r in roles:
        names=['train','selection','calibration','test'];partition([r[k+'_trials'] for k in names],d.trial_id)
        for k in names:require(set(r[k+'_trials'])==set(d[d.fold==r[k+'_fold']].trial_id),'Charging manifest mismatch')
    return dict(trials=238,condition_groups=int(d.condition_group.nunique()),folds=4,scope='trial/group and retained fingerprint manifest; no physical EV/EVSE identity or raw interpolation assurance')

def verify(folder):
    return {k:fn(Archive(folder,k)) for k,fn in [('Motor',motor),('Inverter',inverter),('Thermal',thermal),('Charging',charging)]}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('packages',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=verify(a.packages);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
