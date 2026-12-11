"""Stateless CUP2 +120 s forecast from four caller-supplied historical snapshots."""
from datetime import datetime, timedelta
from numeric_runtime import finite, thermal

SIGNALS = {'temp': (-40, 200, 7.5), 'stator': (-20, 250, 15),
           'speed': (0, 254, 3), 'ambient': (-40, 215, 30),
           'aux': (-20000, 20000, 3)}


def clock(value):
    if not isinstance(value, str) or 'T' not in value:
        raise ValueError('Expected source-local ISO timestamp')
    t = datetime.fromisoformat(value)
    if t.tzinfo is not None:
        raise ValueError('Timezone conversion not supported')
    return t


def features(snapshots, sessions):
    if not isinstance(snapshots, list) or len(snapshots) != 4:
        raise ValueError('Four consecutive snapshots required')
    times, temps = [], []
    session = None
    for i, row in enumerate(snapshots):
        if not isinstance(row, dict) or row.get('asset_id') != 'CUP2':
            raise ValueError('Only CUP2 research snapshots supported')
        sid = row.get('session_id')
        if not isinstance(sid, str) or not sid.startswith('CUP2_') or sid not in sessions:
            raise ValueError('Unknown segment')
        if session is not None and sid != session:
            raise ValueError('Mixed segments')
        session = sid
        source_start, first, last = map(clock, sessions[sid])
        now = clock(row.get('time'))
        if not first <= now <= last or now.microsecond or now.second % 10:
            raise ValueError('Invalid segment clock')
        if times and now-times[-1] != timedelta(seconds=10):
            raise ValueError('Nonconsecutive snapshots')
        times.append(now)
        for k in SIGNALS if i == 3 else ('temp',):
            lo, hi, ttl = SIGNALS[k]
            value, age = row.get(k), row.get(k+'_age_s')
            source = clock(row.get(k+'_source_time'))
            if not finite(value) or not lo <= value <= hi or not finite(age) or not 0 <= age <= ttl:
                raise ValueError('Invalid or stale measurement')
            if source < source_start or source > now or abs((now-source).total_seconds()-age) > 1e-6:
                raise ValueError('Invalid measurement provenance')
        temps.append(float(row['temp']))
    row = snapshots[-1]
    f = {k: float(row[k]) for k in SIGNALS}
    f.update(slope=(temps[-1]-temps[0])/30, air_delta=f['temp']-f['ambient'], motor_delta=f['stator']-f['temp'])
    return f


def predict_history(bundle, snapshots, sessions):
    f = features(snapshots, sessions)
    now = clock(snapshots[-1]['time'])
    result = thermal(bundle, f)
    result.update(asset_id='CUP2', session_id=snapshots[-1]['session_id'],
                  as_of=now.isoformat(), target_time=(now+timedelta(seconds=120)).isoformat(),
                  observed_at_issue_c=f['temp'], fault_probability=None,
                  trained_model_inference=True, historical_research_only=True,
                  input_provenance='caller_asserted', archived_parity_verified=False,
                  scope='Caller-supplied CUP2 research snapshots; not a live fault diagnosis')
    return result
