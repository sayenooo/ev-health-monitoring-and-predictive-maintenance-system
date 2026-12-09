"""Fail-closed archive replay of source adapters, NASA SOH and pinned Charging A/B."""
import argparse, hashlib, json, os, subprocess, sys, time, zipfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
NASA_BLOB='f81e5cec140a292f8deb8a801433d2066d11f782'
NASA_HASHES={'policy_summary.csv':'67fea4eb57eb4063fe51f01bdefac9c936f9584c46aedc4dc74def8a97d03770','prequential_predictions.csv':'9f6435ee7573ae192aa7392612c5fefca8020516030f972aec4dbf665609634b'}
CHARGING_HASH='0211a3fe390df350a1ef592b8f5e67e115c8a7cd0bed38d719f6305b9adeca8b'

def require(ok,msg):
    if not ok:raise ValueError(msg)

def digest(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def verify(packages,output,reference,workers=4):
    start=time.monotonic();packages=Path(packages).resolve();output=Path(output).resolve()
    require(not output.exists() and not output.is_relative_to(packages) and not output.is_relative_to(ROOT),'fresh output outside source/repo required')
    require(1<=workers<=4,'workers must be 1..4')
    registry=json.loads((ROOT/'components/research_packages.json').read_text())['packages'];archives={k:packages/v['file'] for k,v in registry.items()}
    require(set(archives)=={'battery','motor','inverter','thermal','charging'},'archive inventory mismatch')
    hashes={k:digest(p) for k,p in archives.items()};require(all(hashes[k]==registry[k]['sha256'] for k in archives),'archive hash mismatch')
    refs=json.loads(Path(reference).read_text())['streams'];refs={k:v['sha256'] if isinstance(v,dict) else v for k,v in refs.items()}
    cases=[(t,'battery','bmw',['--trip',t],'completed_windows.csv',['--electrical-baseline','--verify-original-raw-windows']) for t in ('TripA01','TripA03','TripA04','TripA13','TripA14','TripA17','TripA18','TripA24')]
    cases.extend((b,'motor','pronostia',['--bearing',b],'completed_features.csv',['--persistence']) for b in ('Bearing1_1','Bearing1_2','Bearing2_1','Bearing2_2','Bearing3_1','Bearing3_2'))
    cases.extend([('motor','motor','motor',['--bearing','K001','--limit','20'],'completed_features.csv',[]),('inverter','inverter','inverter',['--device','Device2','--session','Device2  1'],'completed_captures.csv',[]),('thermal','thermal','thermal',['--asset','CUP2','--session','CUP2_00305'],'completed_snapshots.csv',[]),('charging','charging','charging_current',['--trial','cf63023d81cb5eab'],'completed_current_voltage.csv',[])])
    require(set(refs)=={c[0] for c in cases},'source reference inventory mismatch')
    output.mkdir(parents=True,exist_ok=False);logdir=output/'logs';logdir.mkdir();src=output/'source';src.mkdir();timings={}
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
    def call(script,args,log):
        with (logdir/log).open('xb') as f:subprocess.run([sys.executable,str(ROOT/'scripts'/script),*map(str,args)],env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=1800)
    def source(case):
        name,component,adapter,options,csv,extra=case;d=src/name;d.mkdir();flag='--original-'+component+'-zip';arc=archives[component]
        call('prepare_'+adapter+'_verified_input.py',[flag,arc,*options,'--output-dir',d/'input'],name+'-prepare.log')
        call('run_'+adapter+'_new_input.py',['--manifest',d/'input/manifest.json','--input',d/'input'/csv,flag,arc,'--output-dir',d/'output',*extra],name+'-run.log')
        require(json.loads((d/'output/summary.json').read_text())['status']=='passed',name+': failed receipt');files=list((d/'output').glob('*.jsonl'));require(len(files)==1,name+': output inventory');h=digest(files[0]);require(h==refs[name],name+': output hash mismatch')
        counts=Counter({k:0 for k in ('records','available','unavailable','reviews','notifications')})
        with files[0].open(encoding='utf8') as f:
            for line in f:
                r=json.loads(line);require(r['identity']['component']==component and r['physical_failure_probability'] is None and r['status'] in ('available','unavailable'),name+': source semantics');counts.update(records=1,available=int(r['status']=='available'),unavailable=int(r['status']=='unavailable'),reviews=int(r['decision']['review']),notifications=int(r['decision']['notification']))
        print('Source verified:',name,counts['records'],flush=True);return name,dict(sha256=h,counts=dict(counts))
    t=time.monotonic()
    with ThreadPoolExecutor(max_workers=min(3,workers)) as pool:streams=dict(pool.map(source,cases))
    totals=Counter()
    for r in streams.values():totals.update(r['counts'])
    require(dict(totals)==dict(records=10957,available=10729,unavailable=228,reviews=80,notifications=4),'source totals drift');timings['sources']=time.monotonic()-t
    t=time.monotonic();sys.path.insert(0,str(ROOT/'src'));from healthcar.online_soh_adaptation import evaluate_replay
    with zipfile.ZipFile(archives['battery']) as z:raw=z.read('HealthCar_Battery/results/nasa_unseen_cells/heldout_cell_predictions.csv')
    require(hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==NASA_BLOB,'NASA input blob mismatch');nasa_input=output/'nasa_input.csv';nasa_input.write_bytes(raw);nasa_dir=output/'nasa_soh';nasa=evaluate_replay(nasa_input,nasa_dir)['protocol'];require(nasa['n_original_predictions']==1784 and nasa['n_prequential_rows']==7136,'NASA counts mismatch');nh={k:digest(nasa_dir/k) for k in NASA_HASHES};require(nh==NASA_HASHES,'NASA output hash mismatch');timings['nasa']=time.monotonic()-t;print('NASA verified',flush=True)
    for stage,script in [('charging_a','verify_pinned_current_runtime.py'),('charging_b','verify_pinned_session_runtime.py')]:
        t=time.monotonic();call(script,[archives['charging'],'--output-dir',output/stage,'--workers',workers],stage+'.log');timings[stage]=time.monotonic()-t;print(stage,'verified',flush=True)
    a=json.loads((output/'charging_a/acceptance.json').read_text());b=json.loads((output/'charging_b/acceptance.json').read_text());require(a['status']==b['status']=='passed','charging receipt failed');require(a['runtime_records']==404488 and b['records']==155841 and a['trials']==238 and b['posts']==92,'charging inventory drift')
    h=hashlib.sha256();n=0
    for stage,receipt,key,folder,aggregate in [('charging_a',a,'trial','results','current_runtime_sha256'),('charging_b',b,'post','','session_runtime_sha256')]:
        sub=hashlib.sha256();folder=output/stage/folder;expected={r[key]+'.jsonl' for r in receipt['rows']};require({p.name for p in folder.glob('*.jsonl')}==expected,'charging output inventory mismatch')
        for r in sorted(receipt['rows'],key=lambda r:r[key]):
            p=folder/(r[key]+'.jsonl');require(digest(p)==r['sha256'],'charging result bytes drift')
            with p.open('rb') as f:
                for line in f:h.update(line);sub.update(line);n+=1
        require(sub.hexdigest()==receipt[aggregate],'charging substream aggregate mismatch')
    require(n==560329 and h.hexdigest()==CHARGING_HASH,'charging combined historical hash mismatch');require({k:digest(p) for k,p in archives.items()}==hashes,'original archive changed')
    report=dict(status='passed',scope='uninterrupted archive research replay: source adapters, NASA frozen forecast adaptation, pinned Charging A/B actual runtimes; not original focused Parquet verifier or field validation',archives=hashes,source=dict(matched_streams=len(streams),totals=dict(totals),streams=streams),nasa=dict(input_git_blob=NASA_BLOB,forecast_rows=1784,policy_rows=7136,hashes=nh),charging=dict(current_records=404488,session_records=155841,total_records=n,combined_runtime_sha256=h.hexdigest(),historical_digest_matches=True,notifications=a['counts']['current_monitoring_notifications']+b['notifications']),stage_seconds=timings,total_seconds=time.monotonic()-start,full_g5_acceptance=False,full_g6_acceptance=False,independent_ev_validation=False)
    dest=output/'workflows.json';partial=dest.with_suffix('.json.partial')
    with partial.open('x',encoding='utf8') as f:json.dump(report,f,indent=2,allow_nan=False);f.write('\n')
    partial.rename(dest);return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--packages-dir',type=Path,required=True);p.add_argument('--output-dir',type=Path,required=True);p.add_argument('--reference',type=Path,required=True);p.add_argument('--workers',type=int,default=4);a=p.parse_args();r=verify(a.packages_dir,a.output_dir,a.reference,a.workers);print(json.dumps({k:v for k,v in r.items() if k!='source'},indent=2))
