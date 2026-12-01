"""Synthetic integration tests; no original-model inference."""
import hashlib
import json
import pytest
from healthcar.research_replay import run
from healthcar.component_results import TASKS


def build(tmp_path):
    root=tmp_path/'input';root.mkdir()
    streams=[]
    for name, task in [('battery','voltage_monitoring'),('motor','bearing_condition_monitoring'),('inverter','conditional_vce_monitoring'),('thermal','coolant_inlet_temperature_monitoring'),('charging','charging_current_response_monitoring')]:
        spec=TASKS[task]
        ident=dict(component=name,asset_id='synthetic_'+name,source_id='synthetic_session',asset_type=spec.asset_type,evidence_domain='synthetic_test_only')
        rows=[]
        for i,(available,review,notification) in enumerate([(False,False,False),(True,True,False),(True,True,True),(False,False,False),(True,False,False),(True,False,False)]):
            stamp=f'2022-01-01T00:00:{i:02}' if spec.time_basis in ('source_measurement_datetime','source_timestamp_timezone_unspecified') else i
            rows.append(dict(**ident,task=task,time_basis=spec.time_basis,as_of=stamp,target=spec.target,horizon=0,horizon_unit=spec.horizon_unit,unit=spec.unit,observed=1 if available and spec.observation_role!='not_provided' else None,estimate=('damaged_state' if spec.kind=='current_classification' else 1) if available else None,interval=None,data_quality=spec.valid_quality if available else 'missing_input',model='synthetic' if available else None,model_version='v1' if available else None,review=review,notification=notification,recommendation='Original advice',fault_probability=None))
        raw=''.join(json.dumps(row)+'\n' for row in rows).encode();path=root/(name+'.jsonl');path.write_bytes(raw)
        streams.append(dict(id=name,path=path.name,sha256=hashlib.sha256(raw).hexdigest(),identity=ident,time_basis=spec.time_basis,tasks=[task]))
    path=root/'scenario.json';path.write_text(json.dumps(dict(schema_version='healthcar.saved_replay.v1',mode='saved_result_playback',streams=streams)))
    return path


def test_all_five_sparse_and_deterministic(tmp_path):
    path=build(tmp_path);a=run(path,tmp_path/'a',warning_mode='sparse');b=run(path,tmp_path/'b',warning_mode='sparse');assert a==b and a['status']=='passed'
    assert len(a['streams'])==5 and not a['warning_policy_validated_for_physical_ev']
    for s in a['streams']:
        w=s['warnings'];raw=(tmp_path/'a'/w['file']).read_bytes();assert hashlib.sha256(raw).hexdigest()==w['sha256'];assert raw==(tmp_path/'b'/w['file']).read_bytes()
        records=[json.loads(x) for x in raw.splitlines()];assert len(records)==6 and all(x['episode'] is None and x['open'] is None for x in records)
        assert w['counts']['original_notifications']==1 and w['counts']['original_reviews']==2


def test_contiguous_and_original_results_unchanged(tmp_path):
    path=build(tmp_path);a=run(path,tmp_path/'plain');b=run(path,tmp_path/'warn',warning_mode='illustrative_contiguous');assert a['status']==b['status']=='passed'
    for s in b['streams']:
        name=s['id']+'.jsonl';assert (tmp_path/'plain'/name).read_bytes()==(tmp_path/'warn'/name).read_bytes()
        events=[json.loads(x) for x in (tmp_path/'warn'/s['warnings']['file']).read_text().splitlines()]
        assert [e['transition'] for e in events]==['unavailable','review_opened','review_continues','suspended_unavailable','reassessing','review_closed']
    assert not list((tmp_path/'plain').glob('*.warning.jsonl'))


@pytest.mark.parametrize('failure',['hash','invalid','duplicate','identity'])
def test_failure_never_publishes_warning_sidecar(tmp_path,failure):
    path=build(tmp_path);manifest=json.loads(path.read_text());last=manifest['streams'][-1];source=path.parent/last['path'];rows=[json.loads(x) for x in source.read_text().splitlines()]
    if failure=='hash': last['sha256']='0'*64
    else:
        if failure=='invalid':rows[-1]['notification']=True
        elif failure=='duplicate':rows.append(rows[-1])
        else:rows[-1]['asset_id']='wrong'
        raw=''.join(json.dumps(row)+'\n' for row in rows).encode();source.write_bytes(raw);last['sha256']=hashlib.sha256(raw).hexdigest()
    path.write_text(json.dumps(manifest));out=tmp_path/'bad';assert run(path,out,warning_mode='sparse')['status']=='failed';assert not list(out.glob('*.warning.jsonl'))


def test_invalid_mode_and_existing_output(tmp_path):
    path=build(tmp_path);out=tmp_path/'out'
    with pytest.raises(ValueError):run(path,out,warning_mode='unknown')
    assert not out.exists();run(path,out)
    with pytest.raises(FileExistsError):run(path,out,warning_mode='sparse')


def test_original_versioned_sparse_examples(tmp_path):
    from pathlib import Path
    from collections import Counter
    path=Path(__file__).resolve().parents[1]/'examples/research_replay/scenario.json'
    a=run(path,tmp_path/'a',warning_mode='sparse')
    b=run(path,tmp_path/'b',warning_mode='sparse')
    plain=run(path,tmp_path/'plain')
    assert a==b and a['status']==plain['status']=='passed'
    assert len(a['streams'])==10
    counts=Counter()
    for s in a['streams']:
        name=s['id']+'.jsonl';w=s['warnings']['file']
        assert (tmp_path/'a'/name).read_bytes()==(tmp_path/'plain'/name).read_bytes()
        assert (tmp_path/'a'/w).read_bytes()==(tmp_path/'b'/w).read_bytes()
        records=[json.loads(x) for x in (tmp_path/'a'/w).read_text(encoding='utf-8').splitlines()]
        assert all(x['episode'] is None and x['open'] is None for x in records)
        counts.update(s['warnings']['counts'])
    assert counts=={'records':15,'unavailable':4,'original_notifications':0,'original_reviews':2,'no_review_observed':9,'review_observed':2}
