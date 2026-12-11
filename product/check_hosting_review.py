"""Fail-closed preflight for selected model hosting or redistribution; no deployment."""
import argparse
import json
from pathlib import Path

KINDS = ('thermal', 'charging')
PURPOSES = ('hosted_inference', 'model_redistribution')


def blockers(policy, kind, purpose):
    if kind not in KINDS or purpose not in PURPOSES:
        raise ValueError('Unknown release scope')
    if not isinstance(policy, dict) or policy.get('schema') != 'healthcar.hosting_review.v1':
        return ['Missing or invalid policy schema']
    components = policy.get('components')
    record = components.get(kind) if isinstance(components, dict) else None
    if not isinstance(record, dict):
        return ['Missing component review']
    problems = []
    if purpose == 'hosted_inference' and policy.get('public_model_hosting_approved') is not True:
        problems.append('Public model hosting not approved')
    if record.get(purpose + '_approved') is not True:
        problems.append('Component permission not approved')
    evidence = record.get(purpose + '_evidence')
    if not isinstance(evidence, str) or not evidence.strip():
        problems.append('Missing documented approval evidence')
    attribution = record.get('attribution_reviewed')
    if attribution is not True:
        problems.append('Attribution review not complete')
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('component', choices=KINDS)
    parser.add_argument('purpose', choices=PURPOSES)
    parser.add_argument('--policy', type=Path, default=Path(__file__).with_name('MODEL_HOSTING_REVIEW.json'))
    args = parser.parse_args()
    try:
        issues = blockers(json.loads(args.policy.read_text(encoding='utf-8')), args.component, args.purpose)
    except (OSError, ValueError, RecursionError):
        issues = ['Policy unreadable or invalid']
    print(json.dumps({'component': args.component, 'purpose': args.purpose,
                      'status': 'BLOCKED' if issues else 'REVIEW_RECORDED', 'blockers': issues,
                      'deployment_verified': False}, indent=2))
    return 2 if issues else 0


if __name__ == '__main__':
    raise SystemExit(main())
