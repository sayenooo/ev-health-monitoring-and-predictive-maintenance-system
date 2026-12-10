"""Descriptive paired held-out-group sensitivity, not independent-population CIs."""
import argparse, hashlib, json, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
PINS={'Battery':'e585f9e9d31e4a35cb74b8d8c8ffb2b6e45f7e5d51641a552067d39b5743c3a6','Motor':'d9a4a245bc387fdee7f8dbf9de8e7354742e22177b025b70e79e974dfdd44472','Inverter':'5ce8d955989ac46a08ed3b327e4fbb63740da5de5a9176647bb3b35293787343','Thermal':'6da89f202900fcab9d2d624ae4fcb34155a7d3c1ea70ad189a22c1a0d254e8b4','Charging':'9907a93b1be4d515933a3dfa29d66b723b0e67f87a8913b1bd91d998f7ab4160'}

def require(ok,msg):
    if not ok: raise ValueError(msg)

def summarize(name,ids,base,selected,metric,group,coverage=None,higher=False):
    ids=list(map(str,ids)); b=np.asarray(base,float); s=np.asarray(selected,float)
    require(len(ids)==len(set(ids))==len(b)==len(s) and len(b)>=3,'paired group inventory')
    require(np.isfinite(b).all() and np.isfinite(s).all() and (b>=0).all() and (s>=0).all(),'invalid metric')
    def gain(b,s):
        return float(s.mean()-b.mean()) if higher else float((b.mean()-s.mean())/b.mean())
    require(higher or (b>0).all(),'zero baseline')
    loo=[gain(np.delete(b,i),np.delete(s,i)) for i in range(len(b))]
    d=s-b if higher else b-s
    out=dict(task=name,metric=metric,group=group,n_groups=len(b),baseline_mean=float(b.mean()),selected_mean=float(s.mean()),gain=gain(b,s),gain_type='absolute' if higher else 'relative',leave_one_out_gain_min=min(loo),leave_one_out_gain_max=max(loo),wins=int((d>1e-12).sum()),ties=int((abs(d)<=1e-12).sum()),losses=int((d< -1e-12).sum()),groups=[dict(id=k,baseline=float(x),selected=float(y),leave_one_out_gain=z) for k,x,y,z in zip(ids,b,s,loo)])
    if coverage is not None:
        c=np.asarray(coverage,float);require(len(c)==len(b) and np.isfinite(c).all() and ((0<=c)&(c<=1)).all(),'coverage')
        out['coverage']=dict(mean=float(c.mean()),minimum=float(c.min()),maximum=float(c.max()),groups_below_nominal_90=int((c<.9).sum()),lowest_group=ids[int(c.argmin())])
    return out

def pair(d,key,metric,base_mask,selected_mask):
    b=d.loc[base_mask].set_index(key,verify_integrity=True).sort_index();s=d.loc[selected_mask].set_index(key,verify_integrity=True).sort_index()
    require(b.index.equals(s.index),'unmatched groups')
    return s.index,b[metric],s[metric],s

def audit(folder):
    out=[]
    for component,pin in PINS.items():
        paths=list(Path(folder).glob('HealthCar_'+component+'*.zip'));require(len(paths)==1,'archive inventory')
        with paths[0].open('rb') as f:require(hashlib.file_digest(f,'sha256').hexdigest()==pin,'archive digest')
        with zipfile.ZipFile(paths[0]) as z:
            def read(path):return pd.read_csv(z.open('HealthCar_'+component+'/'+path))
            if component=='Battery':
                d=read('results/monitoring_model_comparison.csv');i,b,s,_=pair(d,'test_trip','test_mae_v',d.model.eq('electrical_ridge'),d.selected);out.append(summarize('Battery A',i,b,s,'MAE V','trip (not physical EV)'))
                d=read('results/nasa_unseen_cells/heldout_cell_metrics.csv')
                for h,g in d.groupby('horizon'):
                    for base in ['persistence','mean_drift']:
                        out.append(summarize(f'Battery B +{h} vs {base}',g.heldout_cell,g[f'test_{base}_mae_pp'],g.test_model_mae_pp,'MAE pp','laboratory cell',g.model_interval_coverage))
            elif component=='Motor':
                d=read('results/models/A_model_comparison.csv')
                for branch,g in d.groupby('branch'):
                    i,b,s,_=pair(g,'fold','test_macro_f1',g.best_tuning_baseline,g.best_tuning_ml);out.append(summarize('Motor A '+branch,i,b,s,'macro F1','outer bearing fold',higher=True))
                d=read('results/models/B_model_comparison.csv');i,b,s,ss=pair(d,'test_bearing','test_mae_log',d.best_tuning_baseline,d.selected);p=read('results/models/B_heldout_forecasts.csv');c=p.groupby('bearing_id').covers.mean().reindex(i);out.append(summarize('Motor B',i,b,s,'MAE log1p RMS','laboratory bearing',c))
            elif component=='Inverter':
                d=read('results/models/model_comparison.csv')
                for task,g in d.groupby('task'):
                    i,b,s,ss=pair(g,'test_device','test_mae',g.best_tuning_baseline,g.best_tuning_ml);out.append(summarize('Inverter '+task,i,b,s,'MAE V','laboratory device',ss.coverage))
            elif component=='Thermal':
                d=read('results/test_metrics.csv')
                for h,g in d.groupby('horizon_s'):
                    i,b,s,ss=pair(g,'test_asset','mae_c',g.model.eq('persistence'),g.selected);out.append(summarize(f'Thermal +{h}s',i,b,s,'MAE °C','vehicle ID',ss.interval_coverage))
            else:
                d=read('results/monitoring/test_metrics.csv');i,b,s,ss=pair(d,'fold','macro_trial_mae_a',d.model.eq('persistence'),d.selected);out.append(summarize('Charging A',i,b,s,'macro-trial MAE A','condition-group fold (not physical EV)',ss.coverage))
    return dict(status='passed',scope='equal-weight held-out group or fold metrics; descriptive leave-one-group-out sensitivity of retained scores, not refitting, CI or independent generalization',archives=PINS,results=out)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archives',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=audit(a.archives)
    with a.output.open('x',encoding='utf8') as f:json.dump(r,f,indent=2,allow_nan=False);f.write('\n')
    for s in r['results']:print(s['task'],s['n_groups'],round(s['gain'],5),round(s['leave_one_out_gain_min'],5),round(s['leave_one_out_gain_max'],5),s['wins'],s['ties'],s['losses'],s.get('coverage',{}))
