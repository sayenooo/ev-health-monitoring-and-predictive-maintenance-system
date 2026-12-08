"""Reproduce the full retained Thermal role-aware playback, not sensor inference."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from healthcar.research_replay import run
from healthcar.replay_dashboard_report import export_report
from healthcar.event_identity import REPLAY_V2

PIN = '6da89f202900fcab9d2d624ae4fcb34155a7d3c1ea70ad189a22c1a0d254e8b4'
MEMBER = 'HealthCar_Thermal/results/healthcar_common_results.jsonl'
IDENT = ('component', 'asset_id', 'source_id', 'asset_type', 'evidence_domain')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify(archive, root):
    with Path(archive).open('rb') as f:
        require(hashlib.file_digest(f, 'sha256').hexdigest() == PIN, 'archive digest mismatch')
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    base = root / 'thermal_input'
    base.mkdir()
    groups, previous = {}, {}
    stats, collisions = Counter(), Counter()
    with zipfile.ZipFile(archive) as z, z.open(MEMBER) as f:
        for line in f:
            r = json.loads(line)
            ident = {k: r[k] for k in IDENT}
            key = tuple(ident.values())
            stream = (key, r['task'], r['horizon'])
            stamp = r['as_of']
            stats.update(records=1, reviews=int(r['review']), notifications=int(r['notification']),
                         unavailable=int(r['data_quality'] != 'valid'), available=int(r['data_quality'] == 'valid'))
            if stream in previous and previous[stream] == stamp:
                collisions[key] += 1
            previous[stream] = stamp
            if key not in groups:
                name = f'thermal_{len(groups):04d}'
                groups[key] = dict(id=name, path=name+'.jsonl', identity=ident, time_basis=r['time_basis'], tasks=set())
            g = groups[key]
            g['tasks'].add(r['task'])
            with (base/g['path']).open('ab') as out:
                out.write(line)
    require(dict(stats) == dict(records=205393, available=169208, unavailable=36185, reviews=5538, notifications=206), 'archive inventory mismatch')
    require(len(groups) == 1683 and len(collisions) == 127 and sum(collisions.values()) == 133, 'stream inventory mismatch')
    for g in groups.values():
        g['tasks'] = sorted(g['tasks'])
        g['sha256'] = hashlib.sha256((base/g['path']).read_bytes()).hexdigest()

    def manifest(name, selected, version=REPLAY_V2):
        path = base/name
        path.write_text(json.dumps(dict(schema_version=version, mode='saved_result_playback', streams=list(selected))), encoding='utf-8')
        return path

    source = manifest('scenario.json', groups.values())
    replay = run(source, root/'thermal_v2', warning_mode='sparse')
    require(replay['status'] == 'passed', replay.get('error', 'replay failed'))
    report = export_report(source, root/'thermal_v2', root/'thermal_dashboard_verified.json')
    require(report['totals'] == dict(stats), 'dashboard inventory drift')
    roles, warnings = Counter(), Counter()
    for g in replay['streams']:
        roles.update(g['event_roles'])
        warnings.update(g['warnings']['counts'])
    require(roles == {'monitoring_assessment':51709, 'input_quality':36185, 'result':117499}, 'role inventory mismatch')
    require(warnings['original_notifications'] == stats['notifications'] and warnings['original_reviews'] == stats['reviews'], 'warning drift')
    subset = manifest('collisions.json', (groups[k] for k in collisions))
    contiguous = run(subset, root/'thermal_contiguous', warning_mode='illustrative_contiguous')
    require(contiguous['status'] == 'passed', contiguous.get('error', 'contiguous replay failed'))
    ct = Counter()
    for g in contiguous['streams']:
        ct.update(g['warnings']['counts'])
    require(ct['records'] == 31040 and ct['suspended_unavailable'] == 270 and ct['original_notifications'] == 30, 'illustrative replay drift')
    legacy = manifest('legacy.json', [groups[next(iter(collisions))]], 'healthcar.saved_replay.v1')
    v1 = run(legacy, root/'thermal_v1_collision', warning_mode='sparse')
    require(v1['status'] == 'failed' and 'duplicate' in v1['error'], 'legacy accepted duplicate clock')
    result = dict(status='passed', scope='full retained Thermal export playback, not inference', source_streams=len(groups),
                  collision_streams=len(collisions), legacy_collisions=sum(collisions.values()), totals=dict(stats),
                  event_roles=dict(roles), sparse_counts=dict(warnings), contiguous_collision_stream_counts=dict(ct),
                  legacy_duplicate_rejected=True, dashboard_recomputed=True, full_g5_acceptance=False, full_g6_acceptance=False)
    (root/'thermal_v2_acceptance.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive', type=Path)
    p.add_argument('--output-dir', required=True, type=Path)
    a = p.parse_args()
    print(json.dumps(verify(a.archive, a.output_dir), indent=2))
