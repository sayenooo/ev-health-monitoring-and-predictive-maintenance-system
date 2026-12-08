import hashlib
import json
from pathlib import Path
from datetime import datetime, timedelta
import pytest
from healthcar.component_results import adapt_result
from healthcar.event_identity import adapt_role_aware, ordered_clock, REPLAY_V2
from healthcar.warning_replay import WarningTracker
from healthcar.research_replay import run
from healthcar.replay_dashboard_report import export_report


def thermal(t, quality=False, review=False, source='S'):
    now=datetime(2022,11,10)+timedelta(seconds=t)
    r=dict(asset_id='CUP5',source_id=source,asset_type='road_ev',component='thermal',task='coolant_inlet_temperature_monitoring',time_basis='source_timestamp_timezone_unspecified',as_of=now.isoformat(),target='coolant_temp_inverter_inlet',horizon=0,horizon_unit='seconds',observed=None,estimate=None,unit='degC',interval=None,data_quality='insufficient_data',model=None,model_version='thermal-v1',review=False,notification=False,recommendation='Original source advice.',evidence_domain='TUM research',fault_probability=None)
    if not quality:
        r.update(observed=15.42,estimate=15.08,interval={'lower':14.36,'upper':15.8},data_quality='valid',model='persistence',review=review,notification=review,forecast_issued_at=(now-timedelta(seconds=10)).isoformat(),expected_snapshot_at=r['as_of'])
    return r


def test_v1_preserved_and_role_explicit():
    a,b=thermal(10),thermal(10,quality=True)
    for raw,role in [(a,'monitoring_assessment'),(b,'input_quality')]:
        legacy=adapt_result(raw);v2=adapt_role_aware(raw);assert v2.pop('event_role')==role
        v2['schema_version']=legacy['schema_version'];assert v2==legacy
    assert ordered_clock(adapt_role_aware(a))<ordered_clock(adapt_role_aware(b))


@pytest.mark.parametrize('bad',[lambda:dict(thermal(10),forecast_issued_at=thermal(10)['as_of']),lambda:dict(thermal(10,quality=True),forecast_issued_at=None),lambda:dict(thermal(10),expected_snapshot_at=None)])
def test_ambiguous_role_rejected(bad):
    with pytest.raises(ValueError):adapt_role_aware(bad())


def test_quality_suspends_and_does_not_clear_episode():
    t=WarningTracker('illustrative_contiguous');a=t.accept(adapt_role_aware(thermal(10,review=True)));b=t.accept(adapt_role_aware(thermal(10,quality=True)))
    assert a['transition']=='review_opened' and b['transition']=='suspended_unavailable' and b['open']
    assert a['original_notification'] and not b['original_notification']
    assert t.accept(adapt_role_aware(thermal(20)))['transition']=='reassessing'
    assert t.accept(adapt_role_aware(thermal(30)))['transition']=='review_closed'


@pytest.mark.parametrize('events',[[thermal(10),thermal(10)],[thermal(10,quality=True),thermal(10,quality=True)],[thermal(10,quality=True),thermal(10)],[thermal(20),thermal(10,quality=True)]])
def test_duplicates_and_reversed_pairs_rejected(events):
    t=WarningTracker();t.accept(adapt_role_aware(events[0]));before=t.counts.copy()
    with pytest.raises(ValueError):t.accept(adapt_role_aware(events[1]))
    assert before==t.counts


def test_source_isolation():
    t=WarningTracker('illustrative_contiguous');t.accept(adapt_role_aware(thermal(10,review=True)))
    assert t.accept(adapt_role_aware(thermal(10,quality=True,source='T')))['transition']=='unavailable'
    assert t.accept(adapt_role_aware(thermal(10,quality=True)))['transition']=='suspended_unavailable'


def manifest(tmp,events,version=REPLAY_V2):
    tmp.mkdir();data=''.join(json.dumps(r)+'\n' for r in events).encode();(tmp/'source.jsonl').write_bytes(data)
    ident=adapt_result(events[0])['identity'];m=dict(schema_version=version,mode='saved_result_playback',streams=[dict(id='thermal',path='source.jsonl',sha256=hashlib.sha256(data).hexdigest(),identity=ident,time_basis=events[0]['time_basis'],tasks=[events[0]['task']])]);p=tmp/'scenario.json';p.write_text(json.dumps(m));return p


def test_replay_and_report_reproduce_all_bytes(tmp_path):
    p=manifest(tmp_path/'src',[thermal(10,review=True),thermal(10,quality=True),thermal(20)])
    a=run(p,tmp_path/'a',warning_mode='sparse');b=run(p,tmp_path/'b',warning_mode='sparse');assert a==b and a['status']=='passed'
    assert a['streams'][0]['event_roles']=={'monitoring_assessment':2,'input_quality':1}
    report=export_report(p,tmp_path/'a',tmp_path/'dashboard.json');assert report['totals']=={'records':3,'available':2,'unavailable':1,'reviews':1,'notifications':1}
    assert report['streams'][0]['event_roles']==a['streams'][0]['event_roles']
    assert (tmp_path/'a/thermal.jsonl').read_bytes()==(tmp_path/'b/thermal.jsonl').read_bytes()


def test_legacy_stays_strict_and_v2_fails_closed_on_real_duplicate(tmp_path):
    for idx,version,rows in [(1,'healthcar.saved_replay.v1',[thermal(10),thermal(10,quality=True)]),(2,REPLAY_V2,[thermal(10),thermal(10)])]:
        p=manifest(tmp_path/f'src{idx}',rows,version);d=tmp_path/f'out{idx}';r=run(p,d,warning_mode='sparse');assert r['status']=='failed' and 'duplicate' in r['error'];assert not (d/'thermal.jsonl').exists()
