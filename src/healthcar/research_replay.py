"""Source-isolated playback of saved legacy results; never model inference."""
from collections import Counter
from contextlib import nullcontext
import hashlib
import json
from pathlib import Path

from healthcar.component_results import adapt_result, ResultInputError
from healthcar.warning_replay import WarningTracker, MODES
from healthcar.event_identity import adapt_role_aware, ordered_clock, REPLAY_V2

SCHEMA = 'healthcar.saved_replay.v1'


def encoded(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False) + '\n').encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ResultInputError(message)


def run(manifest_path, output_dir, *, warning_mode=None):
    """Fail closed; partial outputs are diagnostic only. Never overwrite a run."""
    require(warning_mode is None or warning_mode in MODES, 'invalid warning mode')
    manifest_path, output_dir = Path(manifest_path).resolve(), Path(output_dir)
    raw_manifest = manifest_path.read_bytes()
    manifest = json.loads(raw_manifest)
    require(isinstance(manifest, dict) and set(manifest) == {'schema_version', 'mode', 'streams'}, 'invalid manifest fields')
    require(manifest['schema_version'] in (SCHEMA, REPLAY_V2) and manifest['mode'] == 'saved_result_playback', 'unsupported schema or mode')
    role_aware = manifest['schema_version'] == REPLAY_V2
    streams = manifest['streams']
    require(isinstance(streams, list) and streams, 'empty streams')
    ids, paths = set(), set()
    for stream in streams:
        require(isinstance(stream, dict) and set(stream) == {'id', 'path', 'sha256', 'identity', 'time_basis', 'tasks'}, 'invalid stream fields')
        require(isinstance(stream['id'], str) and stream['id'].isascii() and stream['id'].replace('_', '').isalnum(), 'invalid stream id')
        require(stream['id'] not in ids, 'duplicate stream id')
        ids.add(stream['id'])
        require(isinstance(stream['path'], str) and not Path(stream['path']).is_absolute(), 'input path must be relative')
        path = (manifest_path.parent / stream['path']).resolve()
        require(path.is_relative_to(manifest_path.parent), 'input escapes manifest directory')
        require(path not in paths, 'duplicate input path')
        paths.add(path)
        require(isinstance(stream['identity'], dict) and set(stream['identity']) == {'component', 'asset_id', 'source_id', 'asset_type', 'evidence_domain'}, 'invalid identity declaration')
        require(isinstance(stream['tasks'], list) and stream['tasks'] and all(isinstance(t, str) for t in stream['tasks']) and len(set(stream['tasks'])) == len(stream['tasks']), 'invalid task declaration')
    output_dir.mkdir(parents=True, exist_ok=False)
    summary = dict(schema_version=manifest['schema_version'], mode=manifest['mode'], manifest_sha256=digest(raw_manifest),
                   status='failed', fully_integrated=False, ev_component_acceptance_changed=False, streams=[])
    report = ['# HealthCar research playback', '', 'Saved results only: no new model inference or EV validation.',
              'Sources have separate identities and clocks. Playback order is not a shared vehicle timeline.', '']
    warning_partials = []
    if warning_mode is not None:
        summary['warning_mode'] = warning_mode
        summary['warning_policy_validated_for_physical_ev'] = False
        report += ['Warning sidecars: ' + warning_mode + '. Existing flags only; no new alerts or diagnosis.', '']
    try:
        for stream in streams:
            path = (manifest_path.parent / stream['path']).resolve()
            source_hash, output_hash = hashlib.sha256(), hashlib.sha256()
            counts, tasks, previous = Counter(), set(), {}
            roles = Counter()
            partial = output_dir / (stream['id'] + '.jsonl.partial')
            examples = {}
            tracker = WarningTracker(warning_mode) if warning_mode is not None else None
            warning_partial = output_dir / (stream['id'] + '.warning.jsonl.partial')
            warning_hash = hashlib.sha256()
            with path.open('rb') as source, partial.open('wb') as target, (warning_partial.open('wb') if tracker is not None else nullcontext()) as warning_target:
                for line_number, raw in enumerate(source, 1):
                    source_hash.update(raw)
                    try:
                        event = json.loads(raw)
                        result = adapt_role_aware(event) if role_aware else adapt_result(event)
                        require(result['identity'] == stream['identity'], 'source identity mismatch')
                        require(result['timing']['time_basis'] == stream['time_basis'], 'clock mismatch')
                        require(result['task'] in stream['tasks'], 'undeclared task')
                        stamp = result['timing']['as_of']
                        require(stamp is not None, 'unknown assessment time')
                        clock = ordered_clock(result)
                        key = (result['task'], result['prediction']['horizon'])
                        require(key not in previous or clock > previous[key], 'duplicate or out-of-order task time')
                        # The v2 ordered clock adds only the documented thermal role tie-breaker.
                        # Strict ordering avoids retaining every event hash.
                        previous[key] = clock
                        data = encoded(result)
                        if tracker is not None:
                            warning_data = encoded(tracker.accept(result))
                            warning_target.write(warning_data)
                            warning_hash.update(warning_data)
                        target.write(data)
                        output_hash.update(data)
                        counts[result['status']] += 1
                        counts['records'] += 1
                        if role_aware:
                            roles[result['event_role']] += 1
                        counts['notifications'] += int(result['decision']['notification'])
                        tasks.add(result['task'])
                        examples.setdefault((result['task'], result['status']), result)
                    except (ValueError, TypeError, KeyError) as exc:
                        raise ResultInputError(f"{stream['id']}:{line_number}: {exc}") from exc
            require(counts['records'] > 0, 'empty input stream')
            require(source_hash.hexdigest() == stream['sha256'], 'source hash mismatch: ' + stream['id'])
            require(tasks == set(stream['tasks']), 'declared task absent: ' + stream['id'])
            partial.rename(partial.with_suffix(''))
            summary['streams'].append(dict(id=stream['id'], identity=stream['identity'], time_basis=stream['time_basis'],
                tasks=sorted(tasks), counts=dict(counts), source_sha256=source_hash.hexdigest(), output_sha256=output_hash.hexdigest()))
            if role_aware:
                summary['streams'][-1]['event_roles'] = dict(roles)
            if tracker is not None:
                warning_partials.append(warning_partial)
                summary['streams'][-1]['warnings'] = dict(counts=dict(tracker.counts),
                    file=warning_partial.with_suffix('').name, sha256=warning_hash.hexdigest())
            report += ['## ' + stream['id'], '', 'Identity: `' + json.dumps(stream['identity'], ensure_ascii=False) + '`',
                       '', 'Clock: ' + stream['time_basis'], '', 'Counts: `' + json.dumps(dict(counts)) + '`', '']
            if role_aware:
                report += ['Event roles: `' + json.dumps(dict(roles)) + '`', '']
            for result in examples.values():
                report += ['```json', json.dumps({k: result[k] for k in ('task', 'status', 'unavailable_reason', 'timing', 'observation', 'prediction', 'decision')}, indent=2, ensure_ascii=False), '```', '']
        for warning_partial in warning_partials:
            warning_partial.rename(warning_partial.with_suffix(''))
        summary['status'] = 'passed'
    except (OSError, ValueError, TypeError, KeyError) as exc:
        summary['error'] = str(exc)
        report += ['## FAILED', '', str(exc), '', 'Do not consume this run as complete.']
    # Publish completion only after the human-readable report is written.
    (output_dir / 'report.md').write_text('\n'.join(report), encoding='utf-8')
    summary_partial = output_dir / 'summary.json.partial'
    summary_partial.write_bytes(encoded(summary))
    summary_partial.rename(output_dir / 'summary.json')
    return summary
