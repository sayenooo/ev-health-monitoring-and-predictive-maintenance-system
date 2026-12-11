"""Verify frozen Charging B on sampled original held-out sessions without Parquet."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from numeric_runtime import load, charging

ARCHIVE_SHA = '9907a93b1be4d515933a3dfa29d66b723b0e67f87a8913b1bd91d998f7ab4160'
ROOT = 'HealthCar_Charging/'


def verify(archive, model):
    with archive.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Archive identity mismatch')
    b = load('charging', model)
    with zipfile.ZipFile(archive) as z:
        dataset = z.read(ROOT+'data/transactions_source/Dataset.zip')
        manifest = json.loads(z.read(ROOT+'data/transactions_source/source_manifest.json'))
        expected = next(x['sha256'] for x in manifest['files'] if x['name']=='Dataset.zip')
        if hashlib.sha256(dataset).hexdigest()!=expected:
            raise ValueError('Raw source identity mismatch')
        with zipfile.ZipFile(io.BytesIO(dataset)) as raw:
            with raw.open('Dataset/Charging_Data.csv') as f:
                d=pd.read_csv(f,encoding='gb18030')
        refs=[]
        with z.open(ROOT+'results/session_risk/healthcar_session_risk_results.jsonl') as f:
            for line in f:
                r=json.loads(line)
                refs.append((int(r['source_id'].rsplit('_',1)[1]),r['estimate'],r['review'],r['notification'],r['as_of']))
    if len(refs)!=155841 or len({r[0] for r in refs})!=len(refs):
        raise ValueError('Unexpected held-out inventory')
    d['row_id']=np.arange(len(d))
    for name in ('Start Time','End Time'):
        d[name]=pd.to_datetime(d[name].str.replace('\t','',regex=False).str.strip(),errors='coerce')
    d['start']=d['Start Time'];d['end']=d['End Time']
    d=d[d.start.notna() & d.end.notna() & (d.end>d.start)].copy()
    d['technical']=d[['is_nonsystem_fault','is_system_issue','is_EV_fault']].max(axis=1)
    d['target30']=((d.technical==1)&((d.end-d.start).dt.total_seconds()<=1800)).astype(int)
    for k in b['categorical']:
        d[k]=d[k].astype(str).str.replace('\t','',regex=False).str.strip()
    d=d.set_index('row_id',drop=False)
    # Fixed systematic sample over chronological archive, no outcome-based selection.
    chosen=[refs[i] for i in np.linspace(0,len(refs)-1,2048,dtype=int)]
    bypost={k:g.sort_values(['end','row_id']) for k,g in d.reset_index(drop=True).groupby('Charging Post ID')}
    cache={}
    max_delta=0.; mismatches=0
    for row_id,p,review,notification,asof in chosen:
        r=d.loc[row_id];post=r['Charging Post ID'];stamp=r.start;t=stamp.value
        if stamp.isoformat()!=asof:raise ValueError('Timestamp identity mismatch')
        if post not in cache:
            g=bypost[post];ends=g.end.astype('datetime64[ns]').astype('int64').to_numpy()
            tech=g.technical.to_numpy();target=g.target30.to_numpy()
            cache[post]=(ends,tech,np.r_[0,np.cumsum(tech)],np.r_[0,np.cumsum(target)])
        ends,tech,ct,cy=cache[post];hi=int(np.searchsorted(ends,t,side='left'))
        x={k:r[k] for k in b['categorical']}
        for w in (7,30):
            lo=int(np.searchsorted(ends,t-w*86400*10**9,side='left'));n=hi-lo
            x[f'log_completed_{w}d']=float(np.log1p(n));x[f'technical_rate_{w}d']=float((ct[hi]-ct[lo]+1)/(n+10));x[f'target30_rate_{w}d']=float((cy[hi]-cy[lo]+1)/(n+10))
        x['has_history']=int(hi>0);x['previous_session_technical']=int(tech[hi-1]) if hi else 0
        x['hours_since_previous_end']=min((t-int(ends[hi-1]))/3.6e12,720.) if hi else 720.
        for name,value,period in [('hour',stamp.hour+stamp.minute/60+stamp.second/3600,24),('weekday',stamp.dayofweek,7),('month',stamp.month-1,12)]:
            x[name+'_sin']=float(np.sin(2*np.pi*value/period));x[name+'_cos']=float(np.cos(2*np.pi*value/period))
        actual=charging(b,x);max_delta=max(max_delta,abs(actual['technical_termination_probability']-p));mismatches+=int(actual['review']!=review or actual['review']!=notification)
    receipt=dict(archive_sha256=ARCHIVE_SHA,archive_rows=len(refs),checked_rows=len(chosen),max_abs_probability_delta=max_delta,policy_mismatches=mismatches,tolerance=1e-9,pass_scoped=max_delta<=1e-9 and mismatches==0,reported_at_equals_end_assumed=True,field_validated=False)
    print(json.dumps(receipt,indent=2));return receipt


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('model',type=Path);a=p.parse_args();raise SystemExit(0 if verify(a.archive,a.model)['pass_scoped'] else 1)
