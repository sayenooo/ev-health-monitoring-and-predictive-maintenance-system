"""Retrospective transfer of the fixed PR54 radius policy to CALCE.
No newly independent validation or model promotion.
"""
import argparse, hashlib, json, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

PIN='e585f9e9d31e4a35cb74b8d8c8ffb2b6e45f7e5d51641a552067d39b5743c3a6'
ROOT='HealthCar_Battery/'
WINDOW=30
RANK=28  # ceil((30+1)*0.9), fixed PR54 policy

def rolling(origins, targets, errors, fixed):
    origins=np.asarray(origins); targets=np.asarray(targets); errors=np.asarray(errors,float)
    if len(origins)!=len(targets) or len(errors)!=len(origins) or not np.isfinite(errors).all() or (errors<0).any() or not np.isfinite(fixed) or fixed<0 or (np.diff(origins)<=0).any() or (np.diff(targets)<=0).any() or (targets<=origins).any():
        raise ValueError('invalid forecast history')
    n=np.searchsorted(targets,origins,side='right')
    return np.array([np.partition(errors[k-WINDOW:k],RANK-1)[RANK-1] if k>=WINDOW else fixed for k in n])

def evaluate(path):
    path=Path(path)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=PIN: raise ValueError('archive digest mismatch')
    with zipfile.ZipFile(path) as z:
        f=pd.read_csv(z.open(ROOT+'results/calce_external/calce_issued_forecasts.csv'))
        raw=pd.read_csv(z.open(ROOT+'data/raw/CALCE_CS2_cycle_level_dataset.csv'))
        protocol=json.loads(z.read(ROOT+'results/calce_external/protocol.json'))
        ref=pd.read_csv(z.open(ROOT+'results/calce_external/external_policy_summary.csv'))
    cells={f'CS2-{i}' for i in range(33,39)}
    if set(f.heldout_cell)!=cells or set(raw.battery_id)!=cells or set(f.horizon)!={1,5,10}: raise ValueError('source inventory mismatch')
    rows=[];checks=0
    for (h,cell),g in f.groupby(['horizon','heldout_cell']):
        g=g.sort_values('origin_cycle'); r=raw[raw.battery_id==cell].sort_values('cycle_number')
        cap=r.discharge_capacity_Ah.to_numpy(float)
        if not np.isfinite(cap).all() or (cap<=0).any() or (np.diff(r.cycle_number)<=0).any(): raise ValueError('invalid raw capacity')
        o=g.origin_cycle.to_numpy(int); t=g.target_cycle.to_numpy(int)
        if not np.array_equal(o,np.arange(6,len(cap)-h+1)) or not np.array_equal(t,o+h): raise ValueError('recorded cycle mismatch')
        soh=100*cap/cap[0]
        current=soh[o-1]; actual=soh[t-1]
        pred=current-100*np.clip((1-current/100)/np.maximum(o-1,1),0,.01)*h
        p=protocol['source_params'][str(h)]; q=p['source_radius_pp']
        if p['selected_model']!='drift_from_origin' or p['calibration_cell']!='B0018' or not g.selected_model.eq('drift_from_origin').all(): raise ValueError('unexpected frozen model')
        for a,b in ((actual,g.true_soh_pct),(pred,g.selected_pred_soh_pct),(pred-q,g.model_lower_pct),(pred+q,g.model_upper_pct)):
            np.testing.assert_allclose(a,b,rtol=0,atol=1e-8)
        err=abs(actual-pred); adaptive=rolling(o,t,err,q)
        for cutoff in (o[len(o)//3],o[2*len(o)//3]):
            future=cap.copy(); future[cutoff:]*=.8; s=100*future/future[0]; changed=s[o-1]-100*np.clip((1-s[o-1]/100)/np.maximum(o-1,1),0,.01)*h
            keep=o<=cutoff
            np.testing.assert_allclose(changed[keep],pred[keep],rtol=0,atol=1e-10)
            np.testing.assert_allclose(rolling(o,t,abs(s[t-1]-changed),q)[keep],adaptive[keep],rtol=0,atol=1e-10);checks+=1
        for policy,band in [('source_fixed',np.full(len(g),q)),('delayed_rolling30',adaptive)]:
            rows.append(dict(horizon=int(h),cell=cell,policy=policy,n=len(g),mae_pp=float(err.mean()),rmse_pp=float(np.sqrt(np.mean(err**2))),coverage=float(np.mean(err<=band)),width_pp=float(np.mean(2*band))))
    summary=[]
    for (h,p),g in pd.DataFrame(rows).groupby(['horizon','policy']):
        w=g.n.to_numpy(); a=dict(horizon=int(h),policy=p,n=int(w.sum()),mae_pp=float(np.average(g.mae_pp,weights=w)),rmse_pp=float(np.sqrt(np.average(g.rmse_pp**2,weights=w))),coverage=float(np.average(g.coverage,weights=w)),width_pp=float(np.average(g.width_pp,weights=w)),min_cell_coverage=float(g.coverage.min()))
        if p=='source_fixed':
            s=ref[(ref.horizon==h)&(ref.policy==p)].iloc[0]
            np.testing.assert_allclose([a['n'],a['mae_pp'],a['coverage'],a['width_pp']],[s.n,s.mae_pp,s.coverage,s.interval_width_pp],rtol=0,atol=1e-8)
        summary.append(a)
    if len(rows)!=36 or checks!=36: raise ValueError('fold count mismatch')
    return dict(archive_sha256=PIN,scope='retrospective_CALCE_secondary_capacity_transfer',independent_ev_validation=False,model_promotion=False,previously_exposed_cells=True,prefix_checks_passed=checks,folds=rows,summary=summary)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive');p.add_argument('--output',required=True);a=p.parse_args();r=evaluate(a.archive);Path(a.output).write_text(json.dumps(r,indent=2,allow_nan=False)+'\n');print(json.dumps(r['summary'],indent=2))
