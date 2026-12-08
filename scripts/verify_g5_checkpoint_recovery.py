"""Verify interrupted source/NASA run and separately retried CSV Charging B.

Publishes a scoped checkpoint receipt only; never claims one uninterrupted
combined workflow, full Charging runtime, or independent EV validation.
"""
import argparse, hashlib, json
from collections import Counter
from pathlib import Path

NASA_BLOB='f81e5cec140a292f8deb8a801433d2066d11f782'
NASA_HASHES={'policy_summary.csv':'67fea4eb57eb4063fe51f01bdefac9c936f9584c46aedc4dc74def8a97d03770','prequential_predictions.csv':'9f6435ee7573ae192aa7392612c5fefca8020516030f972aec4dbf665609634b'}
CHARGING_REF='bca2a17b5405ba7911c61b1a573565e03dbd7b8530b82f7fc6f62edbe00535a7'
TOTALS=dict(records=10957,available=10729,unavailable=228,reviews=80,notifications=4)
STREAMS={**{t:'battery' for t in ('TripA01','TripA03','TripA04','TripA13','TripA14','TripA17','TripA18','TripA24')},**{b:'motor' for b in ('Bearing1_1','Bearing1_2','Bearing2_1','Bearing2_2','Bearing3_1','Bearing3_2')},'motor':'motor','inverter':'inverter','thermal':'thermal','charging':'charging'}

def require(ok,message):
    if not ok:raise ValueError(message)

def digest(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def verify(root,charging,registry,packages,reference):
    root,charging,registry,packages,reference=map(Path,(root,charging,registry,packages,reference))
    require(not (root/'workflows.json').exists(),'interrupted run must not have a success receipt')
    pins=json.loads(registry.read_text())['packages'];require(set(pins)==set(STREAMS.values()),'archive inventory');archives={k:digest(packages/v['file']) for k,v in pins.items()};require(all(archives[k]==v['sha256'] for k,v in pins.items()),'archive hash mismatch')
    refs=json.loads(reference.read_text())['streams'];require(set(refs)==set(STREAMS),'source reference inventory mismatch');require({p.name for p in (root/'source').iterdir() if p.is_dir()}==set(STREAMS),'source directory inventory mismatch')
    totals=Counter();streams={}
    for name,component in STREAMS.items():
        out=root/'source'/name/'output';receipt=out/'summary.json';require(json.loads(receipt.read_text())['status']=='passed',f'{name}: adapter not passed');files=list(out.glob('*.jsonl'));require(len(files)==1,f'{name}: output inventory');p=files[0];h=digest(p);require(h==refs[name],f'{name}: output hash mismatch');counts=Counter({k:0 for k in TOTALS})
        with p.open(encoding='utf-8') as f:
            for line in f:
                r=json.loads(line);require(r['identity']['component']==component and r['physical_failure_probability'] is None and r['status'] in ('available','unavailable'),'invalid source result');counts.update(records=1,available=int(r['status']=='available'),unavailable=int(r['status']=='unavailable'),reviews=int(r['decision']['review']),notifications=int(r['decision']['notification']))
        totals.update(counts);streams[name]=dict(sha256=h,receipt_sha256=digest(receipt),counts=dict(counts))
    require(dict(totals)==TOTALS,'source count mismatch')
    nasa=(root/'nasa_input.csv').read_bytes();require(hashlib.sha1(f'blob {len(nasa)}\0'.encode()+nasa).hexdigest()==NASA_BLOB,'NASA input hash mismatch');hashes={k:digest(root/'nasa_soh'/k) for k in NASA_HASHES};require(hashes==NASA_HASHES,'NASA output hash mismatch');protocol=json.loads((root/'nasa_soh/protocol.json').read_text());require(protocol['n_original_predictions']==1784 and protocol['n_prequential_rows']==7136,'NASA inventory mismatch')
    receipt=charging/'charging_companion_acceptance.json';r=json.loads(receipt.read_text());g=r['gate'];require(r['status']=='passed' and r['raw_rows']==441077 and r['valid_rows']==441072 and r['test_rows']==155841 and r['notifications']==14785 and r['altered_prediction_rejected'] and g['reference_rows']==155841 and g['reference_sha256']==CHARGING_REF and g['reference_untouched'] and g['strict_nonprobability_fields'] and g['max_numeric_abs_difference']==0,'Charging gate mismatch');require(digest(charging/'charging_package/results/session_risk/healthcar_session_risk_results.jsonl')==CHARGING_REF,'Charging frozen reference changed')
    return dict(status='passed',scope='checkpoint verification after interrupted source/NASA run and separate Charging CSV retry',uninterrupted_combined_workflow=False,original_full_focused_charging_runtime=False,archives=archives,source=dict(matched_streams=len(streams),totals=dict(totals),streams=streams),nasa=dict(input_git_blob=NASA_BLOB,forecast_rows=1784,policy_rows=7136,hashes=hashes),charging=dict(receipt_sha256=digest(receipt),test_rows=r['test_rows'],notifications=r['notifications'],brier=r['brier'],average_precision=r['average_precision'],roc_auc=r['roc_auc'],gate=g,seconds=r['seconds']),full_g5_acceptance=False,full_g6_acceptance=False,independent_ev_validation=False)

def publish(path,value):
    path=Path(path);require(not path.exists(),'output exists');partial=path.with_suffix(path.suffix+'.partial')
    with partial.open('x',encoding='utf-8') as f:json.dump(value,f,indent=2,allow_nan=False);f.write('\n')
    partial.rename(path)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--interrupted-run',required=True,type=Path);p.add_argument('--charging-retry',required=True,type=Path);p.add_argument('--registry',required=True,type=Path);p.add_argument('--packages-dir',required=True,type=Path);p.add_argument('--reference',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args();publish(a.output,verify(a.interrupted_run,a.charging_retry,a.registry,a.packages_dir,a.reference));print('Checkpoint verification passed; not an uninterrupted combined workflow.')
