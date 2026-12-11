"""Private research feature-level inference; no public API or field claims."""
import hashlib
import json
import math
import struct
from pathlib import Path

PINS = {
    'thermal': (5389195, 'da430ebec3e18029a3031487f0c2dd202d376faa81e9bc8dd41c6aef9724fa01', 'healthcar.thermal.cup2.rf120.v1'),
    'charging': (122492, '17ae1e92f5979809ab7a882be2c4ad48bcc402aedf48f98ba654288152ddb1fa', 'healthcar.charging.hgb.v1'),
}


def load(kind, path):
    size, sha, schema = PINS[kind]
    with Path(path).open('rb') as stream:
        raw = stream.read(size + 1)
    if len(raw) != size or hashlib.sha256(raw).hexdigest() != sha:
        raise ValueError('Unverified model export')
    bundle = json.loads(raw)
    if bundle['schema'] != schema:
        raise ValueError('Unexpected schema')
    return bundle


def finite(x):
    return type(x) in (int, float) and math.isfinite(x)


def sigmoid(x):
    return 1 / (1 + math.exp(-x)) if x >= 0 else math.exp(x) / (1 + math.exp(x))


def thermal(bundle, row):
    if set(row) != set(bundle['features']) or not all(finite(v) for v in row.values()):
        raise ValueError('Invalid Thermal features')
    x = [struct.unpack('f', struct.pack('f', row[k]))[0] for k in bundle['features']]
    if not all(map(math.isfinite, x)):
        raise ValueError('Float32 overflow')
    values = []
    for tree in bundle['trees']:
        i = 0
        while tree['left'][i] != -1:
            i = (tree['left'] if x[tree['feature'][i]] <= tree['threshold'][i] else tree['right'])[i]
        values.append(tree['value'][i])
    p = row['temp'] + sum(values) / len(values)
    q = bundle['q90']
    if not all(map(math.isfinite, (p, p-q, p+q))):
        raise ValueError('Nonfinite output')
    return {'estimate_c': p, 'lower_c': p-q, 'upper_c': p+q, 'horizon_s': 120,
            'field_validated': False, 'scope': 'Prepared research features only'}


def charging(bundle, row):
    if set(row) != set(bundle['numeric'] + bundle['categorical']):
        raise ValueError('Invalid Charging features')
    if any(type(row[k]) is not str for k in bundle['categorical']):
        raise ValueError('Expected categorical strings')
    if any(row[k] is not None and not finite(row[k]) for k in bundle['numeric']):
        raise ValueError('Invalid numeric feature')
    x = [m.get(row[k]) for k, m in zip(bundle['categorical'], bundle['category_maps'])]
    x += [row[k] for k in bundle['numeric']]
    score = bundle['baseline']
    for tree in bundle['trees']:
        i = 0
        while len(tree[i]) != 1:
            f, t, bits, missing_left, left, right = tree[i]
            v = x[f]
            go_left = missing_left if v is None else (bool((bits[int(v)//32] >> (int(v)%32)) & 1) if bits is not None else v <= t)
            i = left if go_left else right
        score += tree[i][0]
    raw = sigmoid(score)
    p = min(1-1e-6, max(1e-6, raw))
    calibrated = sigmoid(bundle['calibration_coef'] * math.log(p/(1-p)) + bundle['calibration_intercept'])
    return {'raw_probability': raw, 'technical_termination_probability': calibrated,
            'review': calibrated >= bundle['threshold'], 'physical_failure_probability': None,
            'field_validated': False, 'scope': 'Prepared research features only'}
