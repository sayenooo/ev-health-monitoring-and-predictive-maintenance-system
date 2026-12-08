"""Recompute a saved replay before exporting source-separated dashboard counts."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from healthcar.research_replay import run, encoded


def export_report(manifest, completed, destination):
    completed, destination = Path(completed), Path(destination)
    if not completed.is_dir() or completed.is_symlink():
        raise ValueError('invalid completed directory')
    if destination.resolve().is_relative_to(completed.resolve()):
        raise ValueError('destination must be outside completed replay')
    def safe_file(name):
        path = completed / name
        if not path.is_file() or path.is_symlink():
            raise ValueError('missing or unsafe replay file: ' + name)
        return path
    raw = safe_file('summary.json').read_bytes()
    summary = json.loads(raw)
    if summary.get('status') != 'passed' or summary.get('warning_mode') != 'sparse':
        raise ValueError('completed sparse warning replay required')
    with TemporaryDirectory() as temp:
        fresh = Path(temp) / 'replay'
        expected = run(manifest, fresh, warning_mode='sparse')
        if expected['status'] != 'passed' or raw != (fresh / 'summary.json').read_bytes():
            raise ValueError('summary does not match independently recomputed replay')
        rows = []
        for stream in expected['streams']:
            for name in (stream['id'] + '.jsonl', stream['warnings']['file']):
                with safe_file(name).open('rb') as actual, (fresh / name).open('rb') as reference:
                    while True:
                        block = actual.read(1024 * 1024)
                        if block != reference.read(1024 * 1024):
                            raise ValueError('replay bytes differ: ' + name)
                        if not block:
                            break
            counts = stream['counts']
            warnings = stream['warnings']['counts']
            rows.append(dict(stream=stream['id'], component=stream['identity']['component'],
                             tasks=stream['tasks'], records=counts['records'],
                             available=counts.get('available', 0), unavailable=counts.get('unavailable', 0),
                             reviews=warnings.get('original_reviews', 0), notifications=warnings.get('original_notifications', 0),
                             source_sha256=stream['source_sha256'], result_sha256=stream['output_sha256'],
                             warning_sha256=stream['warnings']['sha256']))
            if 'event_roles' in stream:
                rows[-1]['event_roles'] = stream['event_roles']
    fields = ('records', 'available', 'unavailable', 'reviews', 'notifications')
    report = dict(schema_version='healthcar.bdapp_dashboard_replay.v1',
                  scope='saved_sparse_replay_not_inference', status='passed',
                  original_manifest_sha256=expected['manifest_sha256'],
                  completed_summary_sha256=hashlib.sha256(raw).hexdigest(),
                  verification='recomputed_summary_and_all_normalized_warning_bytes',
                  full_g5_acceptance=False, independent_ev_acceptance=False,
                  inferred_episodes=0, streams=rows,
                  totals={k: sum(row[k] for row in rows) for k in fields})
    with destination.open('xb') as target:
        target.write(encoded(report))
    return report
