"""Retrospective NASA laboratory drift baseline: fixed vs causal delayed-feedback radius.
Uses the original archive's held-out/calibration roles; no model promotion.
"""
import argparse, hashlib, json, math, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

PIN = 'e585f9e9d31e4a35cb74b8d8c8ffb2b6e45f7e5d51641a552067d39b5743c3a6'
ROOT = 'HealthCar_Battery/'
HORIZONS = (1, 5, 10)
ALPHA = .10
WINDOW = 30

def radius(errors):
    a = np.sort(np.asarray(errors, dtype=float))
    k = math.ceil((len(a) + 1) * (1 - ALPHA))
    if not len(a) or not np.isfinite(a).all() or (a < 0).any() or k > len(a):
        raise ValueError('insufficient or invalid calibration residuals')
    return float(a[k-1])

def forecasts(cell, horizon):
    g = cell.sort_values('discharge_index')
    idx = g.discharge_index.to_numpy(int)
    cap = g.capacity_ah.to_numpy(float)
    if len(idx) < 30 or (np.diff(idx) != 1).any() or not np.isfinite(cap).all() or (cap <= 0).any():
        raise ValueError('invalid source history')
    soh = cap / cap[0]
    origin = np.arange(5, len(idx)-horizon)
    current = soh[origin]
    rate = np.clip((1-current)/np.maximum(idx[origin]-1,1),0,.01)
    return pd.DataFrame({'origin_cycle':idx[origin], 'target_cycle':idx[origin+horizon],
                         'pred':100*(current-rate*horizon), 'actual':100*soh[origin+horizon]})

def causal_radii(test, q):
    # Prediction at t may use only errors whose true target was observed by t.
    pending = test.sort_values('target_cycle')
    matured=[]; pos=0; out=[]
    for row in test.itertuples(index=False):
        while pos<len(pending) and pending.iloc[pos].target_cycle <= row.origin_cycle:
            old=pending.iloc[pos]; matured.append(abs(old.actual-old.pred)); pos+=1
        out.append(radius(matured[-WINDOW:]) if len(matured)>=WINDOW else q)
    return np.asarray(out)

def evaluate(path):
    path=Path(path)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=PIN: raise ValueError('archive hash mismatch')
    with zipfile.ZipFile(path) as z:
        with z.open(ROOT+'data/processed/nasa_capacity.csv') as f: data=pd.read_csv(f)
        meta=json.loads(z.read(ROOT+'results/nasa_unseen_cells/protocol.json'))
        with z.open(ROOT+'results/nasa_unseen_cells/heldout_cell_predictions.csv') as f: original=pd.read_csv(f)
    groups={k:g for k,g in data.groupby('battery_id')}
    if set(groups)!={'B0005','B0006','B0007','B0018'}: raise ValueError('cell inventory')
    rows=[]; checks=0
    for role in meta['outer_roles']:
        h=int(role['horizon']); cell=role['heldout_cell']; cal=role['calibration_cell']; fit=set(role['fit_ids'])
        if h not in HORIZONS or fit|{cell,cal}!=set(groups) or len(fit)!=2 or cell==cal or {cell,cal}&fit: raise ValueError('role leakage')
        test=forecasts(groups[cell],h); calibration=forecasts(groups[cal],h)
        saved=original[(original.horizon==h)&(original.heldout_cell==cell)].sort_values('origin_cycle')
        if len(saved)!=len(test) or not np.array_equal(saved.origin_cycle,test.origin_cycle) or not np.array_equal(saved.target_cycle,test.target_cycle): raise ValueError('forecast origin drift')
        if not np.allclose(saved.mean_drift_pred_soh_pct,test.pred,rtol=0,atol=1e-9) or not np.allclose(saved.true_soh_pct,test.actual,rtol=0,atol=1e-9): raise ValueError('archive prediction mismatch')
        q=radius(abs(calibration.actual-calibration.pred)); adaptive=causal_radii(test,q)
        # Change only future capacity measurements: earlier predictions and bands must stay identical.
        for cutoff in [int(test.origin_cycle.iloc[len(test)//3]),int(test.origin_cycle.iloc[2*len(test)//3])]:
            altered=groups[cell].copy(); altered.loc[altered.discharge_index>cutoff,'capacity_ah']*=.8
            changed=forecasts(altered,h); prefix=test.origin_cycle<=cutoff
            if not np.allclose(changed.pred[prefix],test.pred[prefix],rtol=0,atol=1e-10) or not np.allclose(causal_radii(changed,q)[prefix],adaptive[prefix],rtol=0,atol=1e-10): raise ValueError('future leakage')
            checks+=1
        err=abs(test.actual-test.pred)
        for policy,band in [('source_fixed',np.full(len(test),q)),('delayed_rolling30',adaptive)]:
            rows.append({'horizon':h,'cell':cell,'calibration_cell':cal,'policy':policy,'n':len(test),'mae_pp':float(err.mean()),'rmse_pp':float(np.sqrt(np.mean(err**2))), 'coverage':float(np.mean(err<=band)), 'mean_width_pp':float(np.mean(2*band))})
    f=pd.DataFrame(rows)
    if len(f)!=24: raise ValueError('fold inventory')
    summaries=[]
    for (h,p),g in f.groupby(['horizon','policy']):
        w=g.n.to_numpy(); summaries.append({'horizon':int(h),'policy':p,'n':int(w.sum()),'mae_pp':float(np.average(g.mae_pp,weights=w)),'rmse_pp':float(np.sqrt(np.average(g.rmse_pp**2,weights=w))),'coverage':float(np.average(g.coverage,weights=w)),'mean_width_pp':float(np.average(g.mean_width_pp,weights=w)),'min_cell_coverage':float(g.coverage.min())})
    return {'archive_sha256':PIN,'status':'retrospective_baseline_evaluation','independent_ev_validation':False,'model_promotion':False,'policy':'fixed drift formula; 90% residual rank; rolling last 30 matured outcomes after warmup; previously exposed cells','prefix_checks_passed':checks,'folds':rows,'summary':summaries}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('archive',type=Path);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    result=evaluate(args.archive);args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n');print(json.dumps(result['summary'],indent=2))
