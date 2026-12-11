"""Audit original private Inverter package without extracting or loading pickle models."""
import argparse, hashlib, json, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
PIN='5ce8d955989ac46a08ed3b327e4fbb63740da5de5a9176647bb3b35293787343'
KEY=['device_id','session_id','epoch','capture_index']
GROUP=['device_id','session_id']
CONTEXT=['supplyVoltage','gateVoltage','switchingFrequency','dutyCycle','highTemp']
A=['setting_'+c for c in CONTEXT]+['gate_q05','gate_q95','on_fraction']
B=A+['vce_now','vce_lag1','vce_lag2','slope_per_s']
def check(x,msg):
    if not x: raise ValueError(msg)
def keys(d,k=KEY):
    check(not d[k].isna().any().any() and not d.duplicated(k).any(),'invalid keys')
    return set(d[k].itertuples(index=False,name=None))
def compare(a,b,cols):
    check(keys(a)==keys(b),'key mismatch')
    j=a.merge(b,on=KEY,suffixes=('_x','_y'),validate='one_to_one')
    errors={}
    for c in cols:
        x,y=j[c+'_x'].to_numpy(float),j[c+'_y'].to_numpy(float)
        check(np.allclose(x,y,atol=(1e-6 if c.endswith('epoch') else 1e-9),rtol=0),c)
        errors[c]=float(np.max(np.abs(x-y)))
    return errors

def audit(path):
    check(hashlib.sha256(path.read_bytes()).hexdigest()==PIN,'original package hash mismatch')
    with zipfile.ZipFile(path) as z:
        check(z.testzip() is None,'ZIP CRC')
        def read(p):return pd.read_csv(z.open('HealthCar_Inverter/results/'+p))
        c=read('modeling_cohort.csv'); f=read('B_causal_features.csv'); t=read('B_future_targets.csv'); p=read('models/heldout_predictions.csv'); s=read('controller_settings.csv'); raw=read('waveform_features.csv')
        cards=json.loads(z.read('HealthCar_Inverter/results/inverter_task_cards.json'))
        roles=cards['outer_device_roles']
        check(cards['A']['inputs']==A and cards['B']['inputs']==B,'feature list')
        check(len(c)==622 and len(f)==574 and len(t)==526 and len(raw)==694,'inventory')
        check(keys(c)<=keys(raw),'raw membership')
        compare(c,raw[raw.set_index(KEY).index.isin(c.set_index(KEY).index)],A+['vce_on_median','setting_epoch'])
        check(c.groupby('session_id').device_id.nunique().eq(1).all(),'session identity')
        ages=[]; settings_count=0; rebuilt=[]; pairs=[]
        for (dev,sess),g in c.groupby(GROUP):
            g=g.sort_values('epoch').copy(); e=g.epoch.to_numpy(); v=g.vce_on_median.to_numpy()
            sg=s[(s.device_id==dev)&(s.session_id==sess)].sort_values('epoch',kind='stable')
            se=sg.epoch.to_numpy(); idx=np.searchsorted(se,e,side='right')-1
            check((idx>=0).all(),'missing earlier setting')
            matched=sg.iloc[idx]; age=e-matched.epoch.to_numpy(); ages.extend(age)
            check(((age>=0)&(age<=60)).all(),'context freshness')
            check(np.allclose(matched.epoch,g.setting_epoch,atol=1e-6,rtol=0),'context epoch')
            for name in CONTEXT:
                check(np.allclose(matched[name],g['setting_'+name],atol=1e-9,rtol=0),'context '+name)
                settings_count+=len(g)
            for i in range(2,len(g)):
                if not (0<e[i]-e[i-1]<=60 and 0<e[i-1]-e[i-2]<=60):continue
                r=g.iloc[i][KEY+A].to_dict();r.update(vce_now=v[i],vce_lag1=v[i-1],vce_lag2=v[i-2],slope_per_s=(v[i]-v[i-2])/(e[i]-e[i-2]),lag1_epoch=e[i-1],lag2_epoch=e[i-2]);rebuilt.append(r)
                eligible=np.flatnonzero((e>=e[i]+48)&(e<=e[i]+72))
                if len(eligible):
                    k=min(eligible,key=lambda k:(abs(e[k]-e[i]-60),e[k]));pairs.append({**{k:r[k] for k in KEY},'target_epoch':e[k],'actual_horizon_s':e[k]-e[i],'target_vce_on':v[k]})
        errors=compare(pd.DataFrame(rebuilt),f,B+['lag1_epoch','lag2_epoch']); target_errors=compare(pd.DataFrame(pairs),t,['target_epoch','actual_horizon_s','target_vce_on'])
        devices=set(c.device_id); tested=[]
        for role in roles:
            ids=[role[k] for k in ('fit','tuning','calibration','test')];check(len(set(ids))==4 and set(ids)==devices,'role overlap');tested.append(role['test'])
            for task,d,truth in [('A',c,'vce_on_median'),('B',t,'target_vce_on')]:
                expected=d[d.device_id==role['test']]; got=p[(p.task==task)&(p.fold==role['fold'])];check(keys(expected)==keys(got),'heldout membership'); j=got.merge(expected,on=KEY,validate='one_to_one',suffixes=('_p','_t'));check(np.allclose(j.observed,j[truth],atol=1e-9,rtol=0),'truth')
                if task=='B':check(np.allclose(j.actual_horizon_s_p,j.actual_horizon_s_t,atol=0,rtol=0),'horizon')
        check(len(tested)==len(set(tested))==4 and set(tested)==devices,'test coverage')
        check(len(p)==1148 and set(p.task)=={'A','B'},'prediction inventory')
        return dict(status='PASS_SCOPED',package_sha256=PIN,zip_crc_pass=True,devices=len(devices),sessions=c.session_id.nunique(),folds=len(roles),declared_role_overlap=0,cohort_rows=len(c),raw_rows=len(raw),A_predictions=int((p.task=='A').sum()),B_predictions=int((p.task=='B').sum()),B_causal_rows=len(f),B_feature_count=len(B),B_feature_values_checked=len(f)*len(B),controller_values_checked=settings_count,controller_age_min_s=float(min(ages)),controller_age_max_s=float(max(ages)),target_pairs=len(t),horizon_min_s=float(t.actual_horizon_s.min()),horizon_max_s=float(t.actual_horizon_s.max()),feature_max_errors=errors,target_max_errors=target_errors,serialized_model_fit_membership_attested=False,whole_ev_inverter_validation=False,model_retrained=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=audit(a.archive);a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+'\n');print(json.dumps(r,indent=2))
