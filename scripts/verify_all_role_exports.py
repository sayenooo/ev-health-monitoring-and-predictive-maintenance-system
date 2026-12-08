"""Canonical v2 adapter and sparse warning digest audit of all retained exports."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import time
import zipfile
ROOT = Path(__file__).resolve().parents[1]
if (ROOT / 'src').exists():
    sys.path.insert(0, str(ROOT / 'src'))
from healthcar.event_identity import adapt_role_aware
from healthcar.research_replay import encoded
from healthcar.warning_replay import WarningTracker
from audit_archive_contract import PACKAGES
EXPECTED = dict(records=776301, available=738782, unavailable=37519, reviews=22895, notifications=15328)

def require(condition, message):
    if not condition:
        raise ValueError(message)

def process(directory, order):
    tracker = WarningTracker('sparse')
    exports = {}
    for component in order:
        name, pin, members = PACKAGES[component]
        path = Path(directory) / name
        with path.open('rb') as f:
            require(hashlib.file_digest(f, 'sha256').hexdigest() == pin, 'archive digest mismatch: ' + component)
        with zipfile.ZipFile(path) as z:
            for member in members:
                source, normalized, warnings = (hashlib.sha256() for _ in range(3))
                counts, roles = Counter(), Counter()
                with z.open(member) as f:
                    for n, line in enumerate(f, 1):
                        try:
                            raw = json.loads(line)
                            require(raw['component'] == component, 'component mismatch')
                            result = adapt_role_aware(raw)
                            warning = tracker.accept(result)
                            require(result['identity'] == {k:raw[k] for k in result['identity']}, 'identity drift')
                            require(result['prediction']['value'] == raw['estimate'] and result['observation']['value'] == raw['observed'] and result['prediction']['interval'] == raw['interval'], 'numeric drift')
                            require(warning['recommendation'] == raw['recommendation'] and warning['original_review'] == raw['review'] and warning['original_notification'] == raw['notification'], 'decision drift')
                            require(warning['episode'] is None and warning['open'] is None and warning['physical_failure_probability'] is None and result['physical_failure_probability'] is None, 'unsupported inference')
                            source.update(line); normalized.update(encoded(result)); warnings.update(encoded(warning))
                            counts.update(records=1, available=int(result['status']=='available'), unavailable=int(result['status']=='unavailable'), reviews=int(raw['review']), notifications=int(raw['notification']))
                            roles[result['event_role']] += 1
                        except (ValueError, TypeError, KeyError) as exc:
                            raise ValueError(f'{component}/{member}:{n}: {exc}') from exc
                exports[member] = dict(component=component, source_sha256=source.hexdigest(), normalized_sha256=normalized.hexdigest(), warning_sha256=warnings.hexdigest(), counts=dict(counts), roles=dict(roles))
                print(component, member.rsplit('/', 1)[-1], counts['records'], flush=True)
    totals = Counter()
    for record in exports.values(): totals.update(record['counts'])
    require(dict(totals) == EXPECTED, 'inventory drift')
    require(tracker.counts['records'] == totals['records'] and tracker.counts['original_reviews'] == totals['reviews'] and tracker.counts['original_notifications'] == totals['notifications'], 'warning totals drift')
    return dict(exports=exports, totals=dict(totals), warning_counts=dict(tracker.counts))

def verify(directory):
    start = time.monotonic()
    a = process(directory, list(PACKAGES))
    first = time.monotonic()-start
    b = process(directory, list(reversed(PACKAGES)))
    second = time.monotonic()-start-first
    require(a == b, 'component order changes output')
    return dict(status='passed', scope='canonical v2 adapter and sparse warning processing of retained exports; no new inference', archives_verified=len(PACKAGES), component_order_reversed_matches=True, first_seconds=first, second_seconds=second, full_g5_acceptance=False, full_g6_acceptance=False, independent_ev_validation=False, **a)

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory', type=Path); p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    result = verify(a.directory)
    with a.output.open('x', encoding='utf-8') as f: json.dump(result, f, indent=2, allow_nan=False); f.write('\n')
