"""Identify original HealthCar archives by SHA-256 without extracting models."""
import argparse
import hashlib
import json
from pathlib import Path

EXPECTED = {
    'thermal': '6da89f202900fcab9d2d624ae4fcb34155a7d3c1ea70ad189a22c1a0d254e8b4',
    'charging': '9907a93b1be4d515933a3dfa29d66b723b0e67f87a8913b1bd91d998f7ab4160',
}


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def inspect(directory, expected=None):
    expected = EXPECTED if expected is None else expected
    if not directory.is_dir():
        raise ValueError('Archive directory does not exist')
    found = {name: [] for name in expected}
    errors = []
    for path in sorted(directory.iterdir()):
        if path.is_symlink() or not path.is_file() or path.suffix.lower() != '.zip':
            continue
        try:
            actual = digest(path)
        except OSError:
            errors.append(path.name)
            continue
        for name, sha in expected.items():
            if actual == sha:
                found[name].append(path.name)
    ready = not errors and all(len(matches) == 1 for matches in found.values())
    return {'archive_identity_verified': ready, 'matches': found,
            'read_errors': errors, 'model_export_verified': False,
            'deployment_verified': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    try:
        result = inspect(args.directory)
    except (ValueError, OSError) as exc:
        parser.exit(2, f'{exc}\n')
    print(json.dumps(result, indent=2))
    return 0 if result['archive_identity_verified'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
