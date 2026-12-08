"""Audit digest-pinned thermal exports and compare causal, session-local radii.

No model refit, new vehicle cohort, physical overheating threshold, or promotion.
The archived forecast inventory was retrospectively selected for target availability.
"""
import argparse
from collections import Counter, defaultdict, deque
import csv
from datetime import datetime, timedelta
import hashlib
import io
import json
import math
from pathlib import Path
import statistics
import zipfile

PIN = '6da89f202900fcab9d2d624ae4fcb34155a7d3c1ea70ad189a22c1a0d254e8b4'
ROOT = 'HealthCar_Thermal/'
ASSETS = {'CUP2', 'CUP3', 'CUP4', 'CUP5'}
HORIZONS = (10, 30, 60, 120)
WINDOW = 30
RANK = 28
EXPECTED = {10: 51709, 30: 46704, 60: 40227, 120: 30568}


def ts(x):
    d = datetime.fromisoformat(x)
    if d.tzinfo is not None:
        raise ValueError('unexpected offset on source-local clock')
    return d


def rolling(records, observations):
    """Records share asset/session/horizon, are sorted by issue. Missing feedback is skipped."""
    pending = deque()
    history = deque(maxlen=WINDOW)
    out = []
    previous = None
    for r in records:
        issue, target, estimate, fixed = r
        if previous is not None and issue <= previous:
            raise ValueError('duplicate/reversed issuance')
        if target <= issue or not math.isfinite(estimate) or not math.isfinite(fixed) or fixed < 0:
            raise ValueError('invalid forecast')
        while pending and pending[0][0] <= issue:
            t, p = pending.popleft()
            if t in observations:
                truth = observations[t]
                if not math.isfinite(truth):
                    raise ValueError('invalid observation')
                history.append(abs(truth-p))
        out.append(sorted(history)[RANK-1] if len(history) == WINDOW else fixed)
        pending.append((target, estimate))
        previous = issue
    return out


def close(a, b):
    if not math.isclose(a, b, rel_tol=0, abs_tol=1e-10):
        raise ValueError(f'reference mismatch {a} != {b}')


def evaluate(path):
    with Path(path).open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != PIN:
            raise ValueError('archive digest mismatch')
    with zipfile.ZipFile(path) as z:
        manifest = json.loads(z.read(ROOT+'EVIDENCE_SHA256.json'))
        if len(manifest) != 66:
            raise ValueError('manifest size')
        for name, expected in manifest.items():
            with z.open(ROOT+name) as f:
                if hashlib.file_digest(f, 'sha256').hexdigest() != expected:
                    raise ValueError('manifest mismatch: '+name)
        roles = json.loads(z.read(ROOT+'results/roles_and_calibration.json'))
        role_map = {(r['test_asset'], r['horizon_s']): r for r in roles}
        if set(role_map) != {(a,h) for a in ASSETS for h in HORIZONS}:
            raise ValueError('role inventory')
        for r in roles:
            if set(r['train_assets']) | {r['test_asset'], r['selection_asset']} != ASSETS or len(set(r['train_assets'])) != 2 or set(r['selection_sessions']) & set(r['calibration_sessions']):
                raise ValueError('role overlap')
        ref = {(r['test_asset'],int(r['horizon_s'])): r for r in csv.DictReader(io.StringIO(z.read(ROOT+'results/test_metrics.csv').decode())) if r['selected']=='True'}
        episodes = {(r['asset_id'],'TUM_UDS_'+r['session_id'],ts(r['time'])) for r in csv.DictReader(io.StringIO(z.read(ROOT+'results/episodes.csv').decode()))}
        observed = defaultdict(dict)
        groups = defaultdict(list)
        counts = Counter()
        notices = set()
        record_keys = set()
        with z.open(ROOT+'results/healthcar_common_results.jsonl') as f:
            for line in f:
                r = json.loads(line)
                asset, source = r['asset_id'],r['source_id']
                if asset not in ASSETS or not source.startswith('TUM_UDS_'+asset+'_') or r['target']!='coolant_temp_inverter_inlet' or r['unit']!='degC' or r['fault_probability'] is not None:
                    raise ValueError('unexpected domain')
                counts[r['data_quality']] += 1
                if r['data_quality']!='valid':
                    if any(r[k] is not None for k in ('observed','estimate','interval')) or r['review'] or r['notification']:
                        raise ValueError('unavailable record with estimate or warning')
                    continue
                issue,target = ts(r['forecast_issued_at']),ts(r['expected_snapshot_at'])
                h = r['horizon'] or 10
                if h not in HORIZONS or target-issue!=timedelta(seconds=h):
                    raise ValueError('wrong horizon')
                a = role_map[asset,h]
                p,q = float(r['estimate']),float(a['q90_c'])
                close(p-r['interval']['lower'],q);close(r['interval']['upper']-p,q)
                if r['model']!=a['selected']:
                    raise ValueError('model mismatch')
                key=(asset,source,h,issue)
                if key in record_keys:
                    raise ValueError('duplicate forecast')
                record_keys.add(key)
                groups[asset,source,h].append((issue,target,p,q))
                if h==10:
                    if r['horizon']!=0 or ts(r['as_of'])!=target or r['observed'] is None:
                        raise ValueError('invalid monitoring observation')
                    obs=observed[asset,source]
                    if target in obs:
                        raise ValueError('duplicate observation')
                    obs[target]=float(r['observed'])
                    if bool(r['review']) != (abs(obs[target]-p)>a['episode_threshold_c']):
                        raise ValueError('review flag drift')
                    if r['notification']:
                        notices.add((asset,source,target))
                elif r['observed'] is not None or ts(r['as_of'])!=issue or r['review'] or r['notification']:
                    raise ValueError('future truth or warning in forecast')
    if counts!={'valid':169208,'insufficient_data':27957,'warmup':8228} or notices!=episodes or len(notices)!=206:
        raise ValueError('record or notification inventory mismatch')
    stats=defaultdict(lambda: {'total':0,'matched':0,'sum_abs':0.,'sum_sq':0.,'fixed_covered':0,'rolling_covered':0,'fixed_width':0.,'rolling_width':0.,'adaptive':0})
    checks=0
    for (asset,source,h),rs in sorted(groups.items()):
        rs.sort(); obs=observed[asset,source]
        rr=rolling(rs,obs)
        if len(rs)>=60:
            cutoff=rs[len(rs)//2][0]
            altered={t:(v+100 if t>cutoff else v) for t,v in obs.items()}
            alt=rolling(rs,altered)
            if any(x!=y for r,x,y in zip(rs,rr,alt) if r[0]<=cutoff):
                raise ValueError('future feedback leakage')
            checks+=1
        s=stats[asset,h]
        for (_,t,p,q),v in zip(rs,rr):
            s['total']+=1
            if t not in obs: continue
            e=abs(obs[t]-p);s['matched']+=1;s['sum_abs']+=e;s['sum_sq']+=e*e
            s['fixed_covered']+=int(e<=q);s['rolling_covered']+=int(e<=v)
            s['fixed_width']+=2*q;s['rolling_width']+=2*v;s['adaptive']+=int(v!=q)
    rows=[]
    for (asset,h),s in sorted(stats.items()):
        n=s['matched'];r=ref[asset,h]
        if s['total']!=int(r['n']) or n==0: raise ValueError('reference count mismatch')
        if h==10:
            close(s['sum_abs']/n,float(r['mae_c']))
            close(s['fixed_covered']/n,float(r['interval_coverage']))
            close(s['fixed_width']/n,float(r['interval_width_c']))
        rows.append(dict(asset=asset,horizon=h,**s,mae=s['sum_abs']/n,rmse=math.sqrt(s['sum_sq']/n),fixed_coverage=s['fixed_covered']/n,rolling_coverage=s['rolling_covered']/n,fixed_mean_width=s['fixed_width']/n,rolling_mean_width=s['rolling_width']/n))
    summary=[]
    for h in HORIZONS:
        g=[r for r in rows if r['horizon']==h]
        n=sum(r['matched'] for r in g);total=sum(r['total'] for r in g)
        if total!=EXPECTED[h]:raise ValueError('horizon inventory mismatch')
        summary.append(dict(horizon=h,total=total,matched=n,unmatched=total-n,macro_vehicle_mae=statistics.mean(r['mae'] for r in g),pooled_rmse=math.sqrt(sum(r['sum_sq'] for r in g)/n),fixed_coverage=sum(r['fixed_covered'] for r in g)/n,rolling_coverage=sum(r['rolling_covered'] for r in g)/n,fixed_mean_width=sum(r['fixed_width'] for r in g)/n,rolling_mean_width=sum(r['rolling_width'] for r in g)/n,changed_radius_count=sum(r['adaptive'] for r in g),min_vehicle_fixed=min(r['fixed_coverage'] for r in g),min_vehicle_rolling=min(r['rolling_coverage'] for r in g)))
    return dict(archive_sha256=PIN,manifest_entries_verified=len(manifest),records=sum(counts.values()),unavailable=counts['insufficient_data']+counts['warmup'],original_notifications=len(notices),prefix_checks=checks,session_horizon_groups=len(groups),scope='retrospective_matched_export_observations_not_new_inference',independent_ev_validation=False,model_promotion=False,threshold_event_validation=False,rows=rows,summary=summary)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive');p.add_argument('--output',required=True);a=p.parse_args();r=evaluate(a.archive);Path(a.output).write_text(json.dumps(r,indent=2,allow_nan=False)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2))
