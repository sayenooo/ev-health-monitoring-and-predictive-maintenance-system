import json
from pathlib import Path
import pytest
from healthcar.research_replay import run
from healthcar.replay_dashboard_report import export_report

MANIFEST = Path(__file__).resolve().parents[1] / 'examples/research_replay/scenario.json'


def test_original_export(tmp_path):
    completed = tmp_path/'replay'
    assert run(MANIFEST, completed, warning_mode='sparse')['status']=='passed'
    a=export_report(MANIFEST,completed,tmp_path/'a.json')
    b=export_report(MANIFEST,completed,tmp_path/'b.json')
    assert a==b and (tmp_path/'a.json').read_bytes()==(tmp_path/'b.json').read_bytes()
    assert a['totals']==dict(records=15,available=11,unavailable=4,reviews=2,notifications=0)
    assert len(a['streams'])==10 and a['inferred_episodes']==0
    assert not a['full_g5_acceptance'] and not a['independent_ev_acceptance']
    with pytest.raises(FileExistsError):export_report(MANIFEST,completed,tmp_path/'a.json')


@pytest.mark.parametrize('name',['summary.json','battery_01.jsonl','battery_01.warning.jsonl'])
def test_tamper(tmp_path,name):
    completed=tmp_path/'replay';run(MANIFEST,completed,warning_mode='sparse')
    p=completed/name;p.write_bytes(p.read_bytes()+b'\n')
    out=tmp_path/'report.json'
    with pytest.raises(ValueError):export_report(MANIFEST,completed,out)
    assert not out.exists()


@pytest.mark.parametrize('name',['battery_01.jsonl','battery_01.warning.jsonl'])
def test_missing(tmp_path,name):
    completed=tmp_path/'replay';run(MANIFEST,completed,warning_mode='sparse');(completed/name).unlink()
    with pytest.raises(ValueError):export_report(MANIFEST,completed,tmp_path/'report.json')


def test_plain_rejected(tmp_path):
    completed=tmp_path/'replay';run(MANIFEST,completed)
    with pytest.raises(ValueError):export_report(MANIFEST,completed,tmp_path/'report.json')


def test_output_inside_rejected(tmp_path):
    completed=tmp_path/'replay';run(MANIFEST,completed,warning_mode='sparse')
    with pytest.raises(ValueError):export_report(MANIFEST,completed,completed/'report.json')
