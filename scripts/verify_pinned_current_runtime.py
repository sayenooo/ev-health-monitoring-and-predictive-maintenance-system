"""Full source-bound Charging A replay through actual single-snapshot runtime."""
import argparse, hashlib, io, json, sys, time, zipfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import groupby
from pathlib import Path
import joblib
import pandas as pd
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'components/charging/scripts')]
from charging_runtime import ChargingCurrentRuntime, SOURCES, StreamFeatures, F, finite
import math
from healthcar.component_results import adapt_result
from healthcar.research_replay import encoded
from read_pinned_charging_grid import decode_pinned_grid
from verify_pinned_session_runtime import compare, require
PREFIX='HealthCar_Charging/'

class CheckedBatchPredictor:
    """Offline row-wise forest predictions; runtime must consume exact causal features in order."""
    def __init__(self,model,x):
        self.x=np.asarray(x,dtype=float).reshape(-1,len(F));self.i=0
        self.y=model.predict(self.x) if len(self.x) else np.empty(0)
        require(self.y.shape==(len(self.x),) and np.isfinite(self.y).all(),'bad batch output')
    def predict(self,x):
        require(self.i<len(self.x) and np.array_equal(np.asarray(x),self.x[self.i:self.i+1]),'causal batch feature mismatch')
        i=self.i;self.i+=1;return self.y[i:i+1]

def batch_features(trial,rows):
    sf=StreamFeatures();binding=SOURCES['trials'][trial];features=[]
    for row in rows:
        t=float(row['time_s']);clean=dict(trial_id=trial,time_s=t)
        require(binding['first_snapshot']-1e-9<=t<=binding['last_snapshot']+1e-9 and math.isclose(t*10,round(t*10),rel_tol=0,abs_tol=1e-8),'invalid source time')
        require(sf.last is None or t>sf.last,'non-increasing time')
        for key in ('current','voltage'):
            clean[key]=float(row[key]) if finite(row.get(key)) else np.nan
            age,source=row.get(key+'_age_s'),row.get(key+'_source_s')
            consistent=finite(age) and finite(source) and source>=binding['time_min_s']-1e-9 and math.isclose(t-source,age,rel_tol=0,abs_tol=1e-9)
            clean[key+'_age_s']=float(age) if consistent else np.inf
        f,_=sf.push(clean)
        if f is not None:features.append([f[k] for k in F])
    return features

def run_trial(args):
    trial,rows,bundle,ref_path,quality,output=args
    expected={};counts=Counter()
    with ref_path.open(encoding='utf-8') as f:
        for line in f:
            event=json.loads(line)
            require(event['asset_id']=='OSF94gkc_trial_'+trial,'trial identity mismatch')
            if event['estimate'] is None:
                counts['current_legacy_quality_records']+=1;continue
            key=event['task'],round(event['as_of'],9)
            require(key not in expected,'duplicate reference');expected[key]=adapt_result(event)
    ordered=rows.sort_values('time_s').to_dict('records')
    batch=None
    if bundle['name']=='random_forest_delta':
        with threadpool_limits(limits=1):batch=CheckedBatchPredictor(bundle['model'],batch_features(trial,ordered))
        bundle=dict(bundle,model=batch)
    runtime=ChargingCurrentRuntime(trial,bundle)
    h=hashlib.sha256();max_delta=0.
    with threadpool_limits(limits=1),output.open('xb') as out:
        for row in ordered:
            row['source_id']=runtime.source_id;result=runtime.step(row)
            require(result['input_quality']==quality.pop(round(row['time_s'],9),'ok'),'input quality mismatch')
            counts['current_input_'+result['input_quality']]+=1;counts['current_input_snapshots']+=1
            for kind in ('monitoring','expectation'):
                actual=result[kind];reference=expected.pop((actual['task'],round(row['time_s'],9)),None)
                if reference is not None:
                    compare(actual,reference,trial);counts['current_available_reference_matches']+=1
                    max_delta=max(max_delta,abs(actual['prediction']['value']-reference['prediction']['value']))
                else:require(actual['status']!='available','unexpected available result')
                counts['current_'+kind+'_'+actual['status']]+=1
                counts['current_'+kind+'_notifications']+=int(actual['decision']['notification'])
                b=encoded(actual);out.write(b);h.update(b)
    require(not expected and not quality,'unconsumed references')
    require(batch is None or batch.i==len(batch.x),'unconsumed batch predictions')
    return dict(trial=trial,counts=dict(counts),sha256=h.hexdigest(),max_prediction_delta=max_delta,batch_predictions=0 if batch is None else batch.i)

def verify(archive,out,workers=4):
    start=time.monotonic();archive=Path(archive);out=Path(out)
    with archive.open('rb') as f:require(hashlib.file_digest(f,'sha256').hexdigest()==SOURCES['package_sha256'],'archive hash mismatch')
    out.mkdir(parents=True,exist_ok=False);refdir=out/'references';refdir.mkdir();results=out/'results';results.mkdir()
    with zipfile.ZipFile(archive) as z:
        for name,sha in SOURCES['files_sha256'].items():
            with z.open(PREFIX+name) as f:require(hashlib.file_digest(f,'sha256').hexdigest()==sha,'source hash mismatch: '+name)
        grid=decode_pinned_grid(z.read(PREFIX+'data/processed/charging_grid_100ms.parquet'))
        grid=grid[grid.trial_id.isin(SOURCES['trials'])];require(grid.trial_id.nunique()==238 and len(grid)==202244,'grid inventory')
        quality_frame=pd.read_csv(z.open(PREFIX+'results/monitoring/input_quality.csv'))
        quality={}
        for trial,rows in quality_frame.groupby('trial_id'):
            q={round(r.time_s,9):r.status for r in rows.itertuples()};require(len(q)==len(rows),'duplicate quality reference');quality[trial]=q
        bundles={i:joblib.load(io.BytesIO(z.read(PREFIX+f'results/monitoring/models/fold{i}.joblib'))) for i in range(4)}
        seen=set()
        with z.open(PREFIX+'results/monitoring/healthcar_charging_results.jsonl') as f:
            for trial,lines in groupby(f,lambda b:json.loads(b)['asset_id'].removeprefix('OSF94gkc_trial_')):
                require(trial in SOURCES['trials'] and trial not in seen,'reference trial inventory');seen.add(trial)
                with (refdir/(trial+'.jsonl')).open('xb') as w:
                    for line in lines:w.write(line)
        require(seen==set(SOURCES['trials']),'missing reference trial')
    print('All pinned files, grid and reference groups verified',flush=True)
    tasks=[(trial,rows,bundles[SOURCES['trials'][trial]['fold']],refdir/(trial+'.jsonl'),quality.pop(trial,{}),results/(trial+'.jsonl')) for trial,rows in grid.groupby('trial_id',sort=True)]
    require(not quality,'unconsumed quality trial')
    records=[];totals=Counter()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for r in pool.map(run_trial,tasks):
            records.append(r);totals.update(r['counts'])
            if len(records)%20==0:print('Trials completed',len(records),flush=True)
    require(len(records)==238 and totals['current_input_snapshots']==202244 and totals['current_available_reference_matches']==401693,'runtime inventory mismatch')
    n=sum(totals['current_'+k+'_'+s] for k in ('monitoring','expectation') for s in ('available','unavailable'));require(n==404488,'result count mismatch')
    h=hashlib.sha256()
    for r in records:
        with (results/(r['trial']+'.jsonl')).open('rb') as f:
            while b:=f.read(1048576):h.update(b)
    report=dict(status='passed',scope='offline Charging A runtime with checked batch forest prediction and sequential state updates; not full combined execution',archive_sha256=SOURCES['package_sha256'],source_artifacts_verified=len(SOURCES['files_sha256']),trials=len(records),runtime_records=n,counts=dict(totals),max_prediction_delta=max(r['max_prediction_delta'] for r in records),batch_predictions=sum(r['batch_predictions'] for r in records),current_runtime_sha256=h.hexdigest(),seconds=time.monotonic()-start,full_g5_acceptance=False,full_g6_acceptance=False,independent_ev_validation=False,rows=records)
    with (out/'acceptance.json').open('x') as f:json.dump(report,f,indent=2,allow_nan=False);f.write('\n')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('--output-dir',type=Path,required=True);p.add_argument('--workers',type=int,default=4);a=p.parse_args();r=verify(a.archive,a.output_dir,a.workers);print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2))
