import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import zipfile
import pytest

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE if (HERE / 'verify_all_role_exports.py').exists() else HERE.parent / 'scripts'
sys.path.insert(0, str(SCRIPTS))
import verify_all_role_exports as m
from healthcar.component_results import TASKS


def row(task, stamp, quality=None):
    spec = TASKS[task]
    r = {k:getattr(spec,k) for k in ('component','target','unit','horizon_unit','time_basis','asset_type')}
    r.update(task=task, asset_id='A',source_id='S',evidence_domain='synthetic',as_of=stamp,horizon=0,observed=15.,estimate=14.,interval={'lower':13.,'upper':15.},data_quality=spec.valid_quality,model='test',model_version='1',review=True,notification=True,recommendation='Original advice.',fault_probability=None)
    if spec.component=='thermal':
        r.update(forecast_issued_at='2022-01-01T00:00:00',expected_snapshot_at=stamp)
    if quality:
        r.update(data_quality=quality, observed=None,estimate=None,interval=None,review=False,notification=False)
        r.pop('forecast_issued_at',None);r.pop('expected_snapshot_at',None)
    return r


def setup(tmp_path, monkeypatch, duplicate=False):
    a=row('voltage_monitoring',10.)
    b=row('coolant_inlet_temperature_monitoring','2022-01-01T00:00:10')
    c=row('coolant_inlet_temperature_monitoring','2022-01-01T00:00:10','insufficient_data')
    p={}
    for component,rows in [('battery',[a,a] if duplicate else [a]),('thermal',[b,c])]:
        name=component+'.zip'; path=tmp_path/name
        with zipfile.ZipFile(path,'w') as z:z.writestr('events.jsonl' if component=='battery' else 'thermal.jsonl',''.join(json.dumps(x)+'\n' for x in rows))
        p[component]=(name,hashlib.sha256(path.read_bytes()).hexdigest(),['events.jsonl' if component=='battery' else 'thermal.jsonl'])
    monkeypatch.setattr(m,'PACKAGES',p)
    monkeypatch.setattr(m,'EXPECTED',dict(records=3,available=2,unavailable=1,reviews=2,notifications=2))


def test_two_pass_role_aware(tmp_path,monkeypatch):
    setup(tmp_path,monkeypatch)
    r=m.verify(tmp_path)
    assert r['component_order_reversed_matches'] and r['totals']==m.EXPECTED
    assert r['exports']['thermal.jsonl']['roles']=={'monitoring_assessment':1,'input_quality':1}
    assert not r['full_g5_acceptance'] and not r['full_g6_acceptance']


def test_duplicate_rejected(tmp_path,monkeypatch):
    setup(tmp_path,monkeypatch,True)
    with pytest.raises(ValueError,match='duplicate'):
        m.verify(tmp_path)


def test_archive_digest_rejected(tmp_path,monkeypatch):
    setup(tmp_path,monkeypatch)
    with (tmp_path/'battery.zip').open('ab') as f:f.write(b'changed')
    with pytest.raises(ValueError,match='digest mismatch'):
        m.verify(tmp_path)
