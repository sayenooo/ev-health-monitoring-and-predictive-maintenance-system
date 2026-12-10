"""Replay recorded tuning-only selection decisions, never choose from test scores."""
import argparse,csv,hashlib,io,json,zipfile
from collections import defaultdict,Counter
from pathlib import Path
PINS={'Battery':'e585f9e9d31e4a35cb74b8d8c8ffb2b6e45f7e5d51641a552067d39b5743c3a6','Motor':'d9a4a245bc387fdee7f8dbf9de8e7354742e22177b025b70e79e974dfdd44472','Inverter':'5ce8d955989ac46a08ed3b327e4fbb63740da5de5a9176647bb3b35293787343','Thermal':'6da89f202900fcab9d2d624ae4fcb34155a7d3c1ea70ad189a22c1a0d254e8b4','Charging':'9907a93b1be4d515933a3dfa29d66b523b0e67f87a8913b1bd91d998f7ab4160'}

def require(ok,msg):
    if not ok:raise ValueError(msg)

def check(rows,group,score,model='model',maximize=False,baseline=None,minimum=None):
    groups=defaultdict(list)
    for r in rows:groups[tuple(r[k] for k in group)].append(r)
    decisions=[]
    for k,g in groups.items():
        require(len({r[model] for r in g})==len(g),'duplicate candidate')
        selected=[r for r in g if r['selected']=='True'];require(len(selected)==1,'selection inventory')
        best=(max if maximize else min)(g,key=lambda r:float(r[score]));expected=best
        base=None;gain=None
        if baseline is not None:
            base=(max if maximize else min)([r for r in g if r[model] in baseline],key=lambda r:float(r[score]));b=float(base[score]);v=float(best[score]);gain=v-b if maximize else (b-v)/b
            if minimum is not None and gain<minimum:expected=base
        require(selected[0][model]==expected[model],f'selection mismatch {k}: {selected[0][model]} != {expected[model]}')
        decisions.append(dict(group=list(k),selected=expected[model],tuning_score=float(expected[score]),baseline=None if base is None else base[model],best_gain=gain))
    return dict(groups=len(decisions),candidates=len(rows),selected=dict(Counter(r['selected'] for r in decisions)),decisions=decisions)

def audit(folder):
    reports={}
    for c,pin in PINS.items():
        paths=list(Path(folder).glob('HealthCar_'+c+'*.zip'));require(len(paths)==1,'archive inventory '+c)
        with paths[0].open('rb') as f:require(hashlib.file_digest(f,'sha256').hexdigest()==pin,'archive digest '+c)
        with zipfile.ZipFile(paths[0]) as z:
            def read(path):return list(csv.DictReader(io.StringIO(z.read('HealthCar_'+c+'/'+path).decode())))
            if c=='Battery':
                reports['battery_a']=check(read('results/monitoring_model_comparison.csv'),['test_trip'],'tune_mae_v')
                reports['battery_b_nasa_historical']=check(read('results/nasa_unseen_cells/inner_validation_comparison.csv'),['horizon','heldout_cell'],'tune_mean_cell_mae_pp')
                p=json.loads(z.read('HealthCar_Battery/results/calce_external/protocol.json'));reports['battery_b_calce']={}
                for h,s in p['source_params'].items():
                    best=min(s['tuning'],key=lambda r:r['tune_mean_cell_mae_pp']);require(best['model']==s['selected_model'],'CALCE source selection');reports['battery_b_calce'][h]=best['model']
            elif c=='Motor':
                reports['motor_a']=check(read('results/models/A_model_comparison.csv'),['fold','branch'],'tuning_macro_f1',maximize=True,baseline=['majority','rms_threshold','logistic'])
                reports['motor_b']=check(read('results/models/B_model_comparison.csv'),['fold'],'tuning_mae_log',baseline=['persistence','local_trend'])
            elif c=='Inverter':
                rows=read('results/models/model_comparison.csv')
                reports['inverter_a']=check([r for r in rows if r['task']=='A'],['fold'],'tuning_mae',baseline=['median','ridge'])
                reports['inverter_b']=check([r for r in rows if r['task']=='B'],['fold'],'tuning_mae',baseline=['persistence','trend'])
            elif c=='Thermal':
                rows=read('results/validation_comparison.csv')
                reports['thermal_a']=check([r for r in rows if r['horizon_s']=='10'],['test_asset','horizon_s'],'validation_macro_session_mae_c',baseline=['persistence'],minimum=.05)
                reports['thermal_b']=check([r for r in rows if r['horizon_s']!='10'],['test_asset','horizon_s'],'validation_macro_session_mae_c',baseline=['persistence'],minimum=.05)
            else:
                reports['charging_a']=check(read('results/monitoring/validation_comparison.csv'),['fold'],'macro_trial_mae_a',baseline=['persistence'],minimum=.05)
                reports['charging_b']=check(read('results/session_risk/selection_comparison.csv'),[],'brier',model='method',baseline=['train_prevalence','causal_charger_history30'],minimum=.05)
    return dict(status='passed',scope='historical tuning-score decision replay only; no new fit, no test-driven selection',archives=PINS,decisions=reports)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archives',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=audit(a.archives)
    with a.output.open('x') as f:json.dump(r,f,indent=2,allow_nan=False);f.write('\n')
    for name,x in r['decisions'].items():print(name,x.get('groups'),x.get('selected',x))
