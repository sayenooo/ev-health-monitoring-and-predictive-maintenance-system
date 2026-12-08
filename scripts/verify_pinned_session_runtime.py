"""Verify actual Charging B runtime using the exact pinned Parquet feature table.
No PyArrow, no refit, no replacement of source bytes. Run from source-only kit or repo.
"""
import argparse, hashlib, json, math, sys, time, zipfile
from collections import Counter, defaultdict
from pathlib import Path
import io
from concurrent.futures import ProcessPoolExecutor
import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from read_pinned_charging_sessions import decode_pinned_sessions
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'components/charging/scripts')]
from charging_runtime import ChargingSessionRiskRuntime, frozen_training_month_encoding, SOURCES, NUM, CAT, FLAGS
from healthcar.component_results import adapt_result
from healthcar.research_replay import encoded
from verify_session_risk import reconstruct
PIN='9907a93b1be4d515933a3dfa29d66b723b0e67f87a8913b1bd91d998f7ab4160'
PREFIX='HealthCar_Charging/'

def require(ok,msg):
    if not ok:raise ValueError(msg)

def compare(a,b,path='result'):
    if isinstance(b,dict):
        require(isinstance(a,dict) and a.keys()==b.keys(),path+': fields');
        for k in b:compare(a[k],b[k],path+'.'+k)
    elif type(b) in (int,float):require(type(a) in (int,float) and math.isclose(a,b,rel_tol=0,abs_tol=1e-9),path+': numeric')
    else:require(type(a) is type(b) and a==b,path+': metadata')


def prepare(archive):
    with Path(archive).open('rb') as f:require(hashlib.file_digest(f,'sha256').hexdigest()==PIN,'archive hash mismatch')
    with zipfile.ZipFile(archive) as z:
        # Validate all source-bound artifacts before model deserialization.
        for name,sha in SOURCES['files_sha256'].items():
            with z.open(PREFIX+name) as f:require(hashlib.file_digest(f,'sha256').hexdigest()==sha,'source hash mismatch: '+name)
        features=decode_pinned_sessions(z.read(PREFIX+'results/session_risk/session_features.parquet'))
        with zipfile.ZipFile(io.BytesIO(z.read(PREFIX+'data/transactions_source/Dataset.zip'))) as inner:
            with inner.open('Dataset/Charging_Data.csv') as f:raw=pd.read_csv(f,encoding='gb18030',usecols=['Start Time','End Time']+CAT+FLAGS)
        require(len(raw)==441077,'raw count');raw['row_id']=np.arange(len(raw))
        for old,new in [('Start Time','start'),('End Time','end')]:raw[new]=pd.to_datetime(raw[old].str.replace('\\t','',regex=False).str.strip(),errors='coerce')
        for c in CAT:raw[c]=raw[c].astype(str).str.replace('\\t','',regex=False).str.strip()
        raw=raw[raw.start.notna()&raw.end.notna()&raw.end.gt(raw.start)].copy();require(len(raw)==441072 and raw[FLAGS].sum(axis=1).eq(1).all(),'valid raw count/outcome codes')
        raw['technical_code']=raw[FLAGS[2:5]].max(axis=1);raw['target30']=(raw.technical_code.eq(1)&(raw.end-raw.start).dt.total_seconds().le(1800)).astype(int)
        aligned=raw.set_index('row_id').loc[features.row_id]
        for col in ['start','end','technical_code','target30']+CAT:require(np.array_equal(aligned[col].to_numpy(),features[col].to_numpy()),'raw feature alignment: '+col)
        independent,cols=reconstruct(raw,features)
        for c in cols:
            require(np.array_equal(independent[c],features[c]) if c=='history_max_end_ns' else np.allclose(independent[c],features[c],rtol=0,atol=1e-12),'history feature mismatch: '+c)
        del independent,aligned
        bundle=joblib.load(io.BytesIO(z.read(PREFIX+'results/session_risk/session_risk_model.joblib')))
        reference=defaultdict(dict)
        with z.open(PREFIX+'results/session_risk/healthcar_session_risk_results.jsonl') as f:
            for line in f:
                r=json.loads(line);post=r['asset_id'].removeprefix('CN_figshare28182251_post_');i=int(r['source_id'].split('row_')[1]);require(i not in reference[post],'duplicate reference');reference[post][i]=r
    require(sum(map(len,reference.values()))==155841,'reference count')
    return raw,features,bundle,reference


def run_post(args):
    post,raw,features,bundle,refs,month,out=args
    runtime=ChargingSessionRiskRuntime(post,bundle,training_month_encoding=month)
    with threadpool_limits(limits=1):
        for row in raw.to_dict('records'):
            row.update(source_id='Figshare28182251v3:row_'+str(row['row_id']),reported_at=row['end']);runtime.record_completion(row)
        runtime.confirm_history_through(SOURCES['session_source']['end'])
        starts=[]
        for row in features.sort_values(['start','row_id']).to_dict('records'):
            actual=runtime._features_at(row['start'],row)
            require(all(math.isclose(actual[k],row[k],rel_tol=0,abs_tol=1e-12) for k in NUM) and actual['history_max_end_ns']==row['history_max_end_ns'],'runtime history drift')
            if row['role']=='test':starts.append({**{k:row[k] for k in CAT},'start':row['start'],'row_id':row['row_id'],'source_id':'Figshare28182251v3:row_'+str(row['row_id'])})
        results=runtime.step_many(starts);require(len(results)==len(starts),'runtime result count')
        h=hashlib.sha256();flags=0;max_delta=0.
        path=out/(post+'.jsonl')
        with path.open('xb') as f:
            for row,result in zip(starts,results):
                ref=adapt_result(refs.pop(row['row_id']));compare(result,ref)
                max_delta=max(max_delta,abs(result['prediction']['value']-ref['prediction']['value']));flags+=int(result['decision']['notification']);b=encoded(result);f.write(b);h.update(b)
        require(not refs,'unconsumed reference')
        single=ChargingSessionRiskRuntime(post,bundle,training_month_encoding=month);single._completed=runtime._completed.copy();single.confirm_history_through(SOURCES['session_source']['end'])
        for row,result in zip(starts[:3],results[:3]):compare(single.step(row),result)
    return dict(post=post,history_rows=len(features),records=len(results),notifications=flags,single_matches=min(3,len(starts)),max_probability_delta=max_delta,sha256=h.hexdigest())


def verify(archive,out,workers=4):
    t=time.monotonic();out=Path(out);out.mkdir(parents=True,exist_ok=False)
    raw,features,bundle,refs=prepare(archive);month=frozen_training_month_encoding(features)
    print('All pinned files and all 441072 independent history features verified',flush=True)
    tasks=[(p,g,features[features[CAT[0]]==p],bundle,refs[p],month,out) for p,g in raw.groupby(CAT[0],sort=True)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows=[]
        for r in pool.map(run_post,tasks):
            rows.append(r)
            if len(rows)%10==0:print('Posts completed',len(rows),flush=True)
    total={k:sum(r[k] for r in rows) for k in ('history_rows','records','notifications','single_matches')};require(total==dict(history_rows=441072,records=155841,notifications=14785,single_matches=276),'runtime totals mismatch')
    h=hashlib.sha256()
    for r in rows:
        with (out/(r['post']+'.jsonl')).open('rb') as f:
            while b:=f.read(1048576):h.update(b)
    report=dict(status='passed',scope='actual Charging B session runtime using exact pinned feature table, not Charging A or combined acceptance',archive_sha256=PIN,posts=len(rows),source_artifacts_verified=len(SOURCES['files_sha256']),**total,max_probability_delta=max(r['max_probability_delta'] for r in rows),session_runtime_sha256=h.hexdigest(),seconds=time.monotonic()-t,rows=rows,full_g5_acceptance=False,full_g6_acceptance=False,independent_ev_validation=False)
    with (out/'acceptance.json').open('x') as f:json.dump(report,f,indent=2,allow_nan=False);f.write('\n')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('--output-dir',type=Path,required=True);p.add_argument('--workers',type=int,default=4);a=p.parse_args();r=verify(a.archive,a.output_dir,a.workers);print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2))
