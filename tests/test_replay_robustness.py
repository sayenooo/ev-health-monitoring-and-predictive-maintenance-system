"""Completion publication and recovery tests using versioned sparse excerpts."""
from pathlib import Path
import shutil
import pytest
from healthcar.research_replay import run
from healthcar.replay_dashboard_report import export_report

MANIFEST = Path(__file__).resolve().parents[1] / 'examples/research_replay/scenario.json'


def test_report_write_failure_does_not_publish_success(tmp_path, monkeypatch):
    original = Path.write_text
    def fail_report(self, *args, **kwargs):
        if self.name == 'report.md':
            raise OSError('injected report write failure')
        return original(self, *args, **kwargs)
    out = tmp_path / 'interrupted'
    with monkeypatch.context() as patch:
        patch.setattr(Path, 'write_text', fail_report)
        with pytest.raises(OSError):
            run(MANIFEST, out, warning_mode='sparse')
    assert not (out/'summary.json').exists()
    with pytest.raises(ValueError):
        export_report(MANIFEST, out, tmp_path/'bad.json')
    with pytest.raises(FileExistsError):
        run(MANIFEST, out, warning_mode='sparse')
    recovered = tmp_path/'recovered'
    assert run(MANIFEST, recovered, warning_mode='sparse')['status'] == 'passed'
    assert export_report(MANIFEST, recovered, tmp_path/'good.json')['totals']['records'] == 15


def test_interrupted_summary_rename(tmp_path, monkeypatch):
    original = Path.rename
    def fail_publish(self, target):
        if self.name == 'summary.json.partial':
            raise OSError('injected publication failure')
        return original(self, target)
    out = tmp_path/'interrupted'
    with monkeypatch.context() as patch:
        patch.setattr(Path, 'rename', fail_publish)
        with pytest.raises(OSError):
            run(MANIFEST, out, warning_mode='sparse')
    assert (out/'summary.json.partial').exists() and not (out/'summary.json').exists()
    with pytest.raises(ValueError):
        export_report(MANIFEST, out, tmp_path/'bad.json')


def test_late_corruption_then_fresh_recovery(tmp_path):
    source = tmp_path/'input'
    shutil.copytree(MANIFEST.parent, source)
    path = source/'thermal_10.jsonl'
    original = path.read_bytes()
    path.write_bytes(original+b'\n')
    failed = tmp_path/'failed'
    assert run(source/'scenario.json', failed, warning_mode='sparse')['status'] == 'failed'
    assert not list(failed.glob('*.warning.jsonl'))
    with pytest.raises(ValueError):
        export_report(source/'scenario.json', failed, tmp_path/'bad.json')
    path.write_bytes(original)
    a,b = tmp_path/'recovered',tmp_path/'reference'
    assert run(source/'scenario.json',a,warning_mode='sparse') == run(MANIFEST,b,warning_mode='sparse')
    assert {p.name:p.read_bytes() for p in a.iterdir()} == {p.name:p.read_bytes() for p in b.iterdir()}
