"""Audit all CUP2 +120s references; optionally recompute with pinned Parquet features."""
import argparse
import hashlib
import io
import json
import math
import zipfile
from datetime import datetime, timedelta
from pathlib import Path
from numeric_runtime import load, thermal

ARCHIVE = '6da89f202900fcab9d2d624ae4fcb34155a7d3c1ea70ad189a22c1a0d254e8b4'
ROOT = 'HealthCar_Thermal/'
EXPECTED = 7629
TOL = 1e-9


def verify(archive, model, recompute=False, narrow=False):
    with archive.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != ARCHIVE:
            raise ValueError('Archive identity mismatch')
    b = load('thermal', model)
    refs = {}
    with zipfile.ZipFile(archive) as z:
        with z.open(ROOT+'results/healthcar_common_results.jsonl') as f:
            for line in f:
                r = json.loads(line)
                if r['asset_id'] != 'CUP2' or r['horizon'] != 120:
                    continue
                key = (r['source_id'].removeprefix('TUM_UDS_'), r['as_of'])
                v, band = r['estimate'], r['interval']
                if (key in refs or r['model'] != 'random_forest_delta' or r['observed'] is not None
                    or r['fault_probability'] is not None or r['review'] or r['notification']
                    or r['data_quality'] != 'valid' or not all(math.isfinite(x) for x in (v,band['lower'],band['upper']))
                    or abs(v-band['lower']-b['q90']) > TOL or abs(band['upper']-v-b['q90']) > TOL
                    or r['forecast_issued_at'] != r['as_of']
                    or datetime.fromisoformat(r['expected_snapshot_at'])-datetime.fromisoformat(r['as_of']) != timedelta(seconds=120)):
                    raise ValueError('Invalid archived reference')
                refs[key] = (v,band['lower'],band['upper'])
        if len(refs) != EXPECTED:
            raise ValueError('Unexpected reference count')
        bytime = {key[1]:value for key,value in refs.items()}
        if len(bytime) != EXPECTED:
            raise ValueError('Ambiguous issue timestamps')
        seen = set()
        delta = 0.0
        with z.open(ROOT+'results/healthcar_thermal_events.jsonl') as f:
            for line in f:
                r = json.loads(line)
                if r['asset_id'] != 'CUP2' or r['horizon_s'] != 120:
                    continue
                t = r['issued_at']; band = r['uncertainty']
                if t in seen or t not in bytime or r['method'] != 'random_forest_delta' or r['input_quality'] != 'ok':
                    raise ValueError('Invalid secondary reference')
                if datetime.fromisoformat(r['target_time'])-datetime.fromisoformat(t) != timedelta(seconds=120):
                    raise ValueError('Unexpected event horizon')
                values = (r['value'],band['lower'],band['upper'])
                if not all(math.isfinite(x) for x in values): raise ValueError('Nonfinite reference')
                delta = max(delta, *(abs(a-c) for a,c in zip(values,bytime[t])))
                seen.add(t)
        if len(seen) != EXPECTED or delta > TOL:
            raise ValueError('Archived reference mismatch')
        receipt = dict(archive_sha256=ARCHIVE, reference_count=len(refs), cross_reference_count=len(seen),
                       cross_reference_max_abs_delta_c=delta, reference_consistency_pass=True,
                       model_recomputed_rows=0, heldout_parity_verified=False, field_validated=False)
        if recompute:
            columns=['asset_id','session_id','time',*b['features']]
            raw=z.read(ROOT+'results/replay_features.parquet')
            if narrow:
                from thermal_parquet_reader import read_columns
                data=read_columns(raw,columns)
                rows=(dict(zip(columns,values)) for values in zip(*(data[k] for k in columns)))
                def convert(row):
                    row['time']=datetime(1970,1,1)+timedelta(microseconds=row['time']//1000)
                    return row
                records=(convert(r) for r in rows if r['asset_id']=='CUP2')
            else:
                import pandas as pd
                df=pd.read_parquet(io.BytesIO(raw),columns=columns)
                records=df[df.asset_id=='CUP2'].to_dict('records')
            keys=set()
            seen = set(); max_delta = 0.0
            for row in records:
                key = (row['session_id'],row['time'].isoformat())
                if key in keys: raise ValueError('Duplicate features')
                keys.add(key)
                if key not in refs: continue
                out = thermal(b,{k:float(row[k]) for k in b['features']})
                values = (out['estimate_c'],out['lower_c'],out['upper_c'])
                max_delta = max(max_delta,*(abs(a-c) for a,c in zip(values,refs[key])))
                seen.add(key)
            if len(seen)!=EXPECTED or max_delta>TOL: raise ValueError('Model parity failed')
            receipt.update(model_recomputed_rows=len(seen), model_max_abs_delta_c=max_delta, heldout_parity_verified=True, parquet_reader='thrift_snappy_scoped' if narrow else 'pandas')
    return receipt


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('model',type=Path);p.add_argument('--recompute',action='store_true');p.add_argument('--narrow-reader',action='store_true');a=p.parse_args()
    print(json.dumps(verify(a.archive,a.model,a.recompute,a.narrow_reader),indent=2))
