"""Audit eligibility and future label provenance of each archived Thermal forecast."""
import argparse,hashlib,json,zipfile
from pathlib import Path
import numpy as np,pandas as pd
from read_pinned_thermal_grid import decode_pinned_grid
PIN='6da89f202900fcab9d2d624ae4fcb34155a7d3c1ea70ad189a22c1a0d254e8b4'

def verify(path):
 with Path(path).open('rb') as f:
  if hashlib.file_digest(f,'sha256').hexdigest()!=PIN:raise ValueError('archive hash')
 with zipfile.ZipFile(path) as z:
  p='HealthCar_Thermal/';g=decode_pinned_grid(z.read(p+'data/processed/thermal_grid_10s.parquet'));g=g.sort_values(['session_id','time']).copy();by=g.groupby('session_id',sort=False)
  g['slope']=(g.temp-by.temp.shift(3))/30;g.loc[~by.temp.transform(lambda s:s.notna().rolling(4).sum().eq(4)),'slope']=np.nan
  g['air_delta']=g.temp-g.ambient;g['motor_delta']=g.stator-g.temp;features=['temp','slope','stator','speed','ambient','aux','air_delta','motor_delta'];complete=g[features].notna().all(axis=1)
  receipt={}; expected={}
  for h in [10,30,60,120]:
   target=by.time.shift(-h//10);source=by.temp_source_time.shift(-h//10);truth=by.temp.shift(-h//10);good=complete.copy()
   for k in range(h//10+1):good &= by.temp.shift(-k).notna()
   q=g.loc[good,['asset_id','session_id','time']].copy();q['target']=target[good];q['source']=source[good];q['truth']=truth[good]
   if not ((q.target-q.time).dt.total_seconds().eq(h)&q.source.gt(q.time)&q.source.le(q.target)).all():raise ValueError('target clock')
   expected[h]={(r.asset_id,r.session_id,r.time.value):(r.target.value,r.truth) for r in q.itertuples()};receipt[str(h)]={'origins':len(q),'by_asset':{str(k):int(v) for k,v in q.asset_id.value_counts().items()}}
  # The earlier issued-at event export retains the complete evaluation cohort.
  seen={h:set() for h in expected}
  with z.open(p+'results/healthcar_thermal_events.jsonl') as f:
   for line in f:
    r=json.loads(line);h=r['horizon_s'];key=(r['asset_id'],None,pd.Timestamp(r['issued_at']).value)
    # The issue-time export omits session id. Grid time is unique within asset.
    if key in seen[h]:raise ValueError('duplicate issue')
    seen[h].add(key)
  for h,d in expected.items():
   k={(a,None,t) for a,s,t in d};
   if k!=seen[h] or len(k)!=len(d):raise ValueError('issue inventory '+str(h))
 return dict(status='passed',scope='exact issued-at evaluation cohort and future-label timestamps; not online emission for unobserved future availability',grid_rows=len(g),complete_feature_origins=int(complete.sum()),horizons=receipt,total=sum(len(d) for d in expected.values()))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('archive');p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=verify(a.archive);a.output.write_text(json.dumps(r,indent=2)+'\n');print(r)
