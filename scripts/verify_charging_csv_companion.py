import argparse,sys,json,zipfile,hashlib,shutil,time
from pathlib import Path
import pandas as pd,numpy as np,joblib
from sklearn.metrics import brier_score_loss,average_precision_score,roc_auc_score
parser=argparse.ArgumentParser(description='Recompute frozen Charging session probabilities directly from original CSV, without Parquet.')
parser.add_argument('archive',type=Path)
parser.add_argument('--output-dir',type=Path,required=True)
parser.add_argument('--repo-root',type=Path,default=Path(__file__).resolve().parents[1],help='Repository root or exact source-only kit')
args=parser.parse_args();root=args.output_dir.resolve();kit=args.repo_root.resolve()/'components/charging';arc=args.archive.resolve();dest=root/'charging_package';start=time.monotonic()
if root.exists() or root.is_relative_to(args.repo_root.resolve()) or arc.is_relative_to(root):raise ValueError('use fresh output directory outside source repository')
root.mkdir(parents=True)

with arc.open('rb') as f:
 if hashlib.file_digest(f,'sha256').hexdigest()!='9907a93b1be4d515933a3dfa29d66b723b0e67f87a8913b1bd91d998f7ab4160':raise ValueError('original Charging archive digest mismatch')
paths=['session_risk_protocol.json','data/transactions_source/source_manifest.json','data/transactions_source/Dataset.zip','data/transactions_source/Code.zip','results/session_risk/session_risk_model.joblib','results/session_risk/summary.json','results/session_risk/healthcar_session_risk_results.jsonl']
with zipfile.ZipFile(arc) as z:
 for p in paths:
  f=dest/p;f.parent.mkdir(parents=True,exist_ok=True)
  with z.open('HealthCar_Charging/'+p) as i,f.open('wb') as o:shutil.copyfileobj(i,o)
for p in ['scripts/prepare_session_risk.py','scripts/verify_session_risk.py','scripts/session_risk_reference_gate.py','reference/runtime_sources.json']:
 f=dest/p;f.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(kit/p,f)
sys.path.insert(0,str(dest/'scripts'));from prepare_session_risk import load;from verify_session_risk import reconstruct,score;from session_risk_reference_gate import verify_recomputation
raw=load();assert len(raw)==441077 and raw[['is_full_charge','is_user_stop','is_nonsystem_fault','is_system_issue','is_EV_fault','is_other_fault']].sum(axis=1).eq(1).all();d=raw[raw.duration_s.gt(0)&raw.start.notna()&raw.end.notna()].sort_values(['start','row_id']).copy();assert len(d)==441072
hour=d.start.dt.hour+d.start.dt.minute/60+d.start.dt.second/3600
for k,v,p in [('hour',hour,24),('weekday',d.start.dt.dayofweek,7),('month',d.start.dt.month-1,12)]:d[k+'_sin']=np.sin(2*np.pi*v/p);d[k+'_cos']=np.cos(2*np.pi*v/p)
d['label_available']=pd.concat([d.end,d.start+pd.Timedelta(minutes=30)],axis=1).min(axis=1)
d['role']='excluded'
for role,lo,hi in [('train','2019-12-31','2021-01-01'),('selection','2021-01-01','2021-04-01'),('calibration','2021-04-01','2021-07-01'),('test','2021-07-01','2022-01-01')]:
 lo,hi=pd.Timestamp(lo),pd.Timestamp(hi);d.loc[d.start.ge(lo)&d.start.lt(hi)&d.label_available.lt(hi)&(d.start+pd.Timedelta(minutes=30)).le(d.end.max()),'role']=role
for col in ['history_max_end_ns','has_history','previous_session_technical']:d[col]=np.int64(-1)
d,cols=reconstruct(d,d);assert (d.history_max_end_ns<d.start.astype('int64')).all();t=d[d.role=='test'].copy();assert len(t)==155841 and t.target30.sum()==17854
O=dest/'results/session_risk';b=joblib.load(O/'session_risk_model.joblib');assert hashlib.sha256((dest/'session_risk_protocol.json').read_bytes()).hexdigest()==b['protocol_sha256'];print('loaded model',b['selected'],flush=True);p=score(b,t);flag=p>=b['threshold'];print('scored',len(t),int(flag.sum()),'Brier',brier_score_loss(t.target30,p),flush=True)
def events():
 for row,prob in zip(t.itertuples(index=False,name=None),p):
  row=dict(zip(t.columns,row));notify=bool(prob>=b['threshold'])
  yield dict(asset_id='CN_figshare28182251_post_'+str(row['Charging Post ID']),source_id='Figshare28182251v3:row_'+str(row['row_id']),asset_type='reported_charging_post_identifier',component='charging',task='session_technical_termination_risk',time_basis='source_local_timestamp_timezone_unconfirmed',as_of=row['start'].isoformat(),target='reported_technical_fault_coded_session_termination',horizon=30,horizon_unit='minutes',observed=None,estimate=float(prob),unit='probability',interval=None,data_quality='retrospective_asof_history_valid_end_code_latency_assumed',model=b['selected'],model_version='charging-session-risk-v1',review=notify,notification=notify,recommendation='Повышен риск зарегистрированного технического завершения сессии в ближайшие 30 минут. Проверьте статус станции и готовность автомобиля к зарядке; причина сбоя не установлена.' if notify else 'Прогноз риска сохранён; низкая оценка не гарантирует успешную зарядку.',evidence_domain='China_released_completed_sessions_temporal_test_known_charging_posts',fault_probability=float(prob),probability_definition='reported technical session termination within 30 min, not physical component failure',history_latest_end=None if row['history_max_end_ns']==-1 else pd.Timestamp(row['history_max_end_ns']).isoformat())
ref=O/'healthcar_session_risk_results.jsonl';gate=verify_recomputation(ref,dest/'reference/runtime_sources.json',events(),expected_rows=len(t));print(gate,flush=True)
# Negative control: changed first event must be rejected without changing the frozen file.
def corrupted_events():
 for i,row in enumerate(events()):
  if i==0:row['estimate']=1.0 if row['estimate']<0.5 else 0.0
  yield row
try:
 verify_recomputation(ref,dest/'reference/runtime_sources.json',corrupted_events(),expected_rows=len(t))
except ValueError as exc:
 if 'numeric prediction drift' not in str(exc):raise
else:raise ValueError('altered prediction accepted')
with ref.open('rb') as f:
 if hashlib.file_digest(f,'sha256').hexdigest()!=gate['reference_sha256']:raise ValueError('reference changed after negative control')
r=dict(status='passed',scope='raw CSV independent history reconstruction and frozen model inference; not full focused runtime',raw_rows=len(raw),valid_rows=len(d),test_rows=len(t),model=b['selected'],brier=brier_score_loss(t.target30,p),average_precision=average_precision_score(t.target30,p),roc_auc=roc_auc_score(t.target30,p),notifications=int(flag.sum()),gate=gate,altered_prediction_rejected=True,seconds=time.monotonic()-start)
(root/'charging_companion_acceptance.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
