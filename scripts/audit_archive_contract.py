"""Audit archived common-contract exports without inference or model promotion."""
import argparse, hashlib, json, math, zipfile
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
PACKAGES={
'battery':('HealthCar_Battery_Completed_Research_Package(2).zip','e585f9e9d31e4a35cb74b8d8c8ffb2b6e45f7e5d51641a552067d39b5743c3a6',['HealthCar_Battery/results/healthcar_battery_events.jsonl']),
'motor':('HealthCar_Motor_Research_Experiments_Package(2).zip','d9a4a245bc387fdee7f8dbf9de8e7354742e22177b025b70e79e974dfdd44472',['HealthCar_Motor/results/models/motor_events.jsonl']),
'inverter':('HealthCar_Inverter_Completed_Research_Package(2).zip','5ce8d955989ac46a08ed3b327e4fbb63740da5de5a9176647bb3b35293787343',['HealthCar_Inverter/results/models/inverter_events.jsonl']),
 'thermal':('HealthCar_Thermal_Research_Package(2).zip','6da89f202900fcab9d2d624ae4fcb34155a7d3c1ea70ad189a22c1a0d254e8b4',['HealthCar_Thermal/results/healthcar_common_results.jsonl']),
'charging':('HealthCar_Charging_Research_Experiments_Package(2).zip','9907a93b1be4d515933a3dfa29d66b723b0e67f87a8913b1bd91d998f7ab4160',['HealthCar_Charging/results/monitoring/healthcar_charging_results.jsonl','HealthCar_Charging/results/session_risk/healthcar_session_risk_results.jsonl'])}
REQUIRED=set('asset_id source_id asset_type component task time_basis as_of target horizon horizon_unit observed estimate unit interval data_quality model model_version review notification recommendation evidence_domain fault_probability'.split())
EXT=set('forecast_issued_at expected_snapshot_at history_latest_end probability_definition'.split())
VALID={'voltage_monitoring':'valid','lab_soh_forecast':'valid_secondary_capacity_measurement','bearing_condition_monitoring':'valid_completed_4s_record','future_vibration_indicator':'valid_observed_vibration_history','conditional_vce_monitoring':'valid_pre_audited_capture','future_vce_indicator':'valid_pre_audited_capture','coolant_inlet_temperature_monitoring':'valid','coolant_inlet_temperature_forecast':'valid','charging_current_response_monitoring':'valid_released_file_snapshot','charging_current_response_expectation':'valid_released_file_snapshot','session_technical_termination_risk':'retrospective_asof_history_valid_end_code_latency_assumed'}
UNAVAILABLE=set('warmup insufficient_data insufficient_valid_history missing_input invalid_data invalid_input invalid_time non_increasing_time missing_or_nonfinite missing_or_invalid_input stale_or_future_context no_supported_waveform_region wrong_physical_device_for_fold source_mismatch stale_or_future_input'.split())
def require(ok,msg):
    if not ok: raise ValueError(msg)
def number(x):return type(x) in (int,float) and math.isfinite(x)
def clock(x):
    if number(x):require(x>=0,'negative clock');return x
    d=datetime.fromisoformat(x);require(d.tzinfo is None,'invented timezone');return d
def validate(r,c):
    require(REQUIRED<=r.keys() and r.keys()<=REQUIRED|EXT,'fields');require(r['component']==c and r['task'] in VALID,'identity')
    require(all(isinstance(r[k],str) and r[k].strip() for k in ('asset_id','source_id','asset_type','evidence_domain','target','unit','recommendation')),'missing provenance')
    require(type(r['review']) is bool and type(r['notification']) is bool and (not r['notification'] or r['review']),'decision')
    avail=r['data_quality']==VALID[r['task']];require(avail or r['data_quality'] in UNAVAILABLE,'quality')
    if avail:
        require(r['model'] and r['model_version'],'model identity');require(number(r['estimate']) or r['task']=='bearing_condition_monitoring' and r['estimate'] in ('healthy_state','damaged_state'),'estimate')
    else:require(r['estimate'] is None and r['interval'] is None and r['fault_probability'] is None and not r['review'] and not r['notification'],'unavailable prediction/alert')
    if r['horizon']>0 and r['task']!='lab_soh_forecast':require(r['observed'] is None,'future observation')
    now=None if r['as_of'] is None and not avail else clock(r['as_of'])
    if r.get('forecast_issued_at') is not None:
        issue=clock(r['forecast_issued_at']);require(now is not None and issue<=now and (r['horizon']==0 or issue==now),'future issue')
    if r.get('history_latest_end') is not None:require(r['task']=='session_technical_termination_risk' and clock(r['history_latest_end'])<now,'future history')
    iv=r['interval']
    if iv is not None:require(number(iv.get('lower')) and number(iv.get('upper')) and iv['lower']<=iv['upper'],'interval')
    if r['task']=='session_technical_termination_risk' and avail:require(0<=r['estimate']<=1 and r['estimate']==r['fault_probability'] and r.get('probability_definition')=='reported technical session termination within 30 min, not physical component failure','risk semantics')
    else:require(r['fault_probability'] is None,'physical fault probability')
    return avail,now
def event_role(r):
    """Only distinguish the two documented Thermal export producers."""
    if r['task']=='coolant_inlet_temperature_monitoring' and r['component']=='thermal':
        if r['data_quality']=='valid':
            require(r.get('forecast_issued_at') is not None and r.get('expected_snapshot_at')==r['as_of'],'thermal assessment origin missing')
            return 'monitoring_assessment'
        require('forecast_issued_at' not in r and 'expected_snapshot_at' not in r,'ambiguous thermal quality event')
        return 'input_quality'
    return 'result'

def event_key(r,now):
    return (r['component'],r['asset_id'],r['source_id'],r['task'],r['horizon'],now,event_role(r))

def audit(directory):
    totals=Counter();tasks=defaultdict(Counter);assets=defaultdict(set);sources=defaultdict(set);exports=[];issues=Counter();examples={};latest={};seen=set();dup=Counter();back=Counter();role_keys=set();role_dup=Counter();role_counts=Counter();legacy_roles={};role_pairs=Counter()
    for c,(name,pin,members) in PACKAGES.items():
        with (Path(directory)/name).open('rb') as f:require(hashlib.file_digest(f,'sha256').hexdigest()==pin,'archive hash '+c)
        with zipfile.ZipFile(Path(directory)/name) as z:
            for member in members:
                h=hashlib.sha256();counts=Counter()
                with z.open(member) as f:
                    for line in f:
                        h.update(line);counts['records']+=1;r=json.loads(line);s=tasks[c,r['task'],r['horizon']];s['records']+=1
                        try:avail,now=validate(r,c);role=event_role(r)
                        except (ValueError,TypeError,KeyError) as e:
                            k=f'{c}/{r["task"]}: {e}';issues[k]+=1;examples.setdefault(k,dict(member=member,line=counts['records'],record=r));continue
                        s['available' if avail else 'unavailable']+=1;s['review']+=r['review'];s['notification']+=r['notification'];counts['accepted']+=1
                        assets[c].add((r['asset_type'],r['asset_id']));sources[c].add(r['source_id']);stream=(c,r['asset_id'],r['source_id'],r['task'],r['horizon'])
                        if now is not None:
                            key=(*stream,now)
                            if key in seen:
                                dup[c]+=1;role_pairs[(c,legacy_roles[key],role)]+=1
                            seen.add(key);legacy_roles[key]=role
                            rk=event_key(r,now)
                            if rk in role_keys:role_dup[c]+=1
                            role_keys.add(rk);role_counts[(c,role)]+=1
                            if stream in latest and now<latest[stream]:back[c]+=1
                            latest[stream]=now
                exports.append(dict(component=c,member=member,sha256=h.hexdigest(),**counts));totals.update(counts);print(c,dict(counts),flush=True)
    return dict(scope='retained_archive_export_audit_not_inference',full_g5_acceptance=False,full_g6_acceptance=False,independent_ev_validation=False,archives_verified=len(PACKAGES),exports=exports,totals=dict(totals),tasks=[dict(component=c,task=t,horizon=h,**s) for (c,t,h),s in sorted(tasks.items())],asset_counts={k:len(v) for k,v in assets.items()},source_id_counts={k:len(v) for k,v in sources.items()},duplicate_identity_clock=dict(dup),role_aware_duplicates=dict(role_dup),role_collision_pairs=[dict(component=c,previous=p,current=n,count=v) for (c,p,n),v in sorted(role_pairs.items())],role_counts=[dict(component=c,role=r,count=v) for (c,r),v in sorted(role_counts.items())],reversed_identity_clock=dict(back),issues=dict(issues),examples=examples)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--output',required=True);a=p.parse_args();r=audit(a.directory);Path(a.output).write_text(json.dumps(r,indent=2,allow_nan=False)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('examples','tasks','exports')},indent=2))
