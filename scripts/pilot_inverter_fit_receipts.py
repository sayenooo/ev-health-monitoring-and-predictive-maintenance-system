"""Isolated Inverter A/B fit provenance pilot using the pinned private research ZIP.
Never unpickle archived estimators. No test scoring or model reselection.
"""
import argparse,hashlib,json,tempfile,zipfile,platform
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn,joblib
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from healthcar.fit_receipts import fit_with_receipt,verify_artifact,manifest,digest,require
PIN='5ce8d955989ac46a08ed3b327e4fbb63740da5de5a9176647bb3b35293787343'
KEY=['device_id','session_id','epoch','capture_index']

def factory(name):
    if name=='ridge':return make_pipeline(StandardScaler(),Ridge(alpha=1))
    if name=='random_forest':return RandomForestRegressor(n_estimators=200,min_samples_leaf=10,random_state=19,n_jobs=1)
    raise ValueError(name)

def prediction_hash(p):return hashlib.sha256(np.ascontiguousarray(p,dtype='<f8').tobytes()).hexdigest()

def run(archive):
    require(digest(archive)==PIN,'source archive hash')
    with zipfile.ZipFile(archive) as z:
        require(z.testzip() is None,'ZIP CRC')
        def read(name):return pd.read_csv(z.open('HealthCar_Inverter/results/'+name))
        cards=json.loads(z.read('HealthCar_Inverter/results/inverter_task_cards.json'))
        a=read('modeling_cohort.csv');b=read('B_causal_features.csv').merge(read('B_future_targets.csv'),on=KEY,validate='one_to_one')
        selections=read('models/model_selection.csv')
        require(len(a)==622 and len(b)==526 and len(selections)==8,'cohort inventory')
        result=[]
        with tempfile.TemporaryDirectory(prefix='inverter-fit-') as tmp:
            for roles in cards['outer_device_roles']:
                for task,d,target in [('A',a,'vce_on_median'),('B',b,'target_vce_on')]:
                    feat=cards[task]['inputs'];fold=roles['fold'];tag=f'Inverter-{task}-{fold}'
                    parts={k:d[d.device_id==roles[k]].copy() for k in ['fit','tuning','calibration','test']}
                    require(len({roles[k] for k in parts})==4,'device overlap')
                    s=selections[(selections.task==task)&(selections.fold==fold)]
                    require(len(s)==1 and s.iloc[0].test_device==roles['test'],'historical selection')
                    name=s.iloc[0].selected
                    kw=dict(features=feat,target=target,key_columns=KEY,group_column='device_id',source_path=archive)
                    rec=dict(run_id=tag,historical_selected_model=name)
                    if task=='A':
                        initial=factory(name);p1=Path(tmp)/(tag+'-fit.joblib')
                        r1=fit_with_receipt(initial,parts['fit'],parts['calibration'],parts['test'],tuning=parts['tuning'],artifact_path=p1,run_id=tag+'-fit',**kw)
                        verify_artifact(r1,p1,archive)
                        tp=initial.predict(parts['tuning'][feat].to_numpy(float))
                        final=factory(name);p2=Path(tmp)/(tag+'-refit.joblib')
                        r2=fit_with_receipt(final,pd.concat([parts['fit'],parts['tuning']],ignore_index=True),parts['calibration'],parts['test'],artifact_path=p2,run_id=tag+'-refit',**kw)
                        verify_artifact(r2,p2,archive)
                        cp=final.predict(parts['calibration'][feat].to_numpy(float))
                        rec.update(initial_fit=r1,final_refit=r2,artifact_hashes_verified=True)
                    else:
                        require(name=='persistence','unexpected B selection')
                        rec.update(roles={k:manifest(v,KEY,feat,target,'device_id')[0] for k,v in parts.items()},fit_invoked=False)
                        tp=parts['tuning'].vce_now.to_numpy(float);cp=parts['calibration'].vce_now.to_numpy(float)
                    q=float(np.quantile(np.abs(parts['calibration'][target].to_numpy(float)-cp),.9,method='higher'))
                    require(np.isfinite(tp).all() and np.isfinite(cp).all() and np.isfinite(q),'invalid prediction or radius')
                    rec.update(tuning_prediction_sha256=prediction_hash(tp),calibration_prediction_sha256=prediction_hash(cp),calibration_q90=q,calibration_rule_executed=True,heldout_scoring_executed=False,actual_candidate_selection_executed=False)
                    result.append(rec)
    require(len(result)==8,'receipt count')
    return dict(scope='isolated prospective fit/refit and calibration rule execution on previously exposed laboratory data; no new test scoring',source_archive_sha256=PIN,zip_crc_pass=True,receipts=result,actual_fits=8,baseline_runs=4,calibration_rules_executed=8,historical_artifacts_replaced=False,artifacts_retained=False,physical_identity_verified=False,scientific_acceptance=False,versions=dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,sklearn=sklearn.__version__,joblib=joblib.__version__))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=run(a.archive);r['executed_script_sha256']=digest(__file__)
    with a.output.open('x') as f:json.dump(r,f,indent=2,allow_nan=False)
    print(json.dumps({k:v for k,v in r.items() if k!='receipts'},indent=2))
