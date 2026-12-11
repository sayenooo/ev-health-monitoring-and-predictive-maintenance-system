"""Local research feature assembly. Completeness is a caller assertion."""
from datetime import datetime, timedelta
import math
from numeric_runtime import charging


def clock(value):
    if not isinstance(value, str):
        raise ValueError('Expected source-local ISO time')
    t = datetime.fromisoformat(value)
    if t.tzinfo is not None or t.isoformat() != value:
        raise ValueError('Expected canonical naive ISO time')
    return t


def features(bundle, start, completions, complete_through):
    t = clock(start['start'])
    if not datetime(2021, 7, 1) <= t < datetime(2022, 1, 1):
        raise ValueError('Outside historical issuance window')
    if clock(complete_through) < t:
        raise ValueError('Incomplete history')
    x = {k: start[k] for k in bundle['categorical']}
    if any(type(x[k]) is not str or x[k] not in m
           for k, m in zip(bundle['categorical'], bundle['category_maps'])):
        raise ValueError('Unknown source category')
    if type(start['row_id']) is not int or start['row_id'] < 0:
        raise ValueError('Invalid start ID')
    seen = set()
    eligible = []
    for r in completions:
        rid = r['row_id']
        if type(rid) is not int or rid < 0 or rid in seen or rid == start['row_id']:
            raise ValueError('Invalid or duplicate completion ID')
        seen.add(rid)
        a, e, reported = (clock(r[k]) for k in ('start', 'end', 'reported_at'))
        if not a < e <= reported or type(r['technical']) is not bool:
            raise ValueError('Invalid completion')
        if r['Charging Post ID'] == x['Charging Post ID'] and e < t and reported < t:
            eligible.append((e, rid, int(r['technical']), int(r['technical'] and (e-a).total_seconds() <= 1800)))
    eligible.sort()
    for w in (7, 30):
        rows = [r for r in eligible if r[0] >= t-timedelta(days=w)]
        n = len(rows)
        x[f'log_completed_{w}d'] = math.log1p(n)
        x[f'technical_rate_{w}d'] = (sum(r[2] for r in rows)+1)/(n+10)
        x[f'target30_rate_{w}d'] = (sum(r[3] for r in rows)+1)/(n+10)
    x['has_history'] = int(bool(eligible))
    x['previous_session_technical'] = eligible[-1][2] if eligible else 0
    x['hours_since_previous_end'] = min((t-eligible[-1][0]).total_seconds()/3600, 720) if eligible else 720
    for name, value, period in [('hour', t.hour+t.minute/60+t.second/3600, 24), ('weekday', t.weekday(), 7), ('month', t.month-1, 12)]:
        angle = 2*math.pi*value/period
        x[name+'_sin'], x[name+'_cos'] = math.sin(angle), math.cos(angle)
    return x


def predict_history(bundle, start, completions, complete_through):
    result = charging(bundle, features(bundle, start, completions, complete_through))
    result.update(history_completeness='caller_asserted', horizon_minutes=30,
                  historical_research_only=True, causal_history_verified=False)
    return result
