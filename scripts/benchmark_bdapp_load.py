"""Synthetic load test of saved-result playback, not model inference."""
import argparse
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path
import platform
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from healthcar.component_results import TASKS
from healthcar.research_replay import run
from healthcar.replay_dashboard_report import export_report


def build(root, per_stream):
    root.mkdir()
    streams=[]
    for task in ('voltage_monitoring','bearing_condition_monitoring','conditional_vce_monitoring','coolant_inlet_temperature_monitoring','charging_current_response_monitoring'):
        spec=TASKS[task];name=spec.component
        ident=dict(component=name,asset_id='synthetic_'+name,source_id='synthetic_session',asset_type=spec.asset_type,evidence_domain='synthetic_load_not_scientific_evidence')
        path=root/(name+'.jsonl');sha=hashlib.sha256()
        with path.open('wb') as target:
            for i in range(per_stream):
                available=i%10!=0;review=available and i%10 in (1,2);notification=review and i%10==2
                stamp=(datetime(2022,1,1)+timedelta(seconds=i)).isoformat() if spec.time_basis in ('source_measurement_datetime','source_timestamp_timezone_unspecified') else i
                row=dict(**ident,task=task,time_basis=spec.time_basis,as_of=stamp,target=spec.target,horizon=0,horizon_unit=spec.horizon_unit,unit=spec.unit,observed=1 if available and spec.observation_role!='not_provided' else None,estimate=('damaged_state' if spec.kind=='current_classification' else 1) if available else None,interval=None,data_quality=spec.valid_quality if available else 'missing_input',model='synthetic' if available else None,model_version='v1' if available else None,review=review,notification=notification,recommendation='Synthetic load test only',fault_probability=None)
                raw=(json.dumps(row)+'\n').encode();sha.update(raw);target.write(raw)
        streams.append(dict(id=name,path=path.name,sha256=sha.hexdigest(),identity=ident,time_basis=spec.time_basis,tasks=[task]))
    manifest=root/'scenario.json';manifest.write_text(json.dumps(dict(schema_version='healthcar.saved_replay.v1',mode='saved_result_playback',streams=streams)))
    return manifest


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--per-stream',type=int,nargs='+',default=[1000,10000])
    args=parser.parse_args()
    if any(n<=0 or n%10 for n in args.per_stream):parser.error('positive multiples of 10 required')
    with TemporaryDirectory() as temp:
        for n in args.per_stream:
            root=Path(temp)/str(n);root.mkdir();manifest=build(root/'input',n)
            a=root/'a';b=root/'b'
            start=perf_counter();first=run(manifest,a,warning_mode='sparse');elapsed=perf_counter()-start
            if first['status']!='passed':raise RuntimeError(first)
            second=run(manifest,b,warning_mode='sparse')
            if first!=second:raise RuntimeError('replay not deterministic')
            start=perf_counter();report=export_report(manifest,a,root/'export.json');export_elapsed=perf_counter()-start
            expected=dict(records=5*n,available=5*n*9//10,unavailable=5*n//10,reviews=5*n*2//10,notifications=5*n//10)
            if report['totals']!=expected:raise RuntimeError('counts mismatch')
            print(json.dumps(dict(scope='synthetic saved-result playback only',python=platform.python_version(),os=platform.system(),records=5*n,replay_seconds=round(elapsed,4),records_per_second=round(5*n/elapsed),export_seconds=round(export_elapsed,4),output_bytes=sum(p.stat().st_size for p in a.iterdir()),totals=report['totals'],deterministic_summary=True,recomputed_bytes_verified=True)),flush=True)


if __name__=='__main__':main()
