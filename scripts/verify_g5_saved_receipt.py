"""Reattest two retained canonical G5 output trees without running models.

The source archive bytes are not re-opened: provenance is validated against
the frozen registry by the existing comparator. Never asserts field validity.
"""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from healthcar.g5_reproducibility import ComparisonError, compare
from healthcar.runtime_inventory import RUNTIME_FILES


def _inventory(directory):
    raw = Path(directory).absolute()
    for part in (raw, *raw.parents):
        if part.is_symlink():
            raise ComparisonError("symlink in run path")
    run = raw.resolve(strict=True)
    if not run.is_dir():
        raise ComparisonError("run is not a directory")
    paths = [
        Path("summary.json"),
        Path("component_run/summary.json"),
        Path("runtime_report/summary.json"),
        *(Path("component_run") / name for name in RUNTIME_FILES.values()),
    ]
    identities = set()
    for rel in paths:
        item = run / rel
        for part in (item, *item.parents):
            if part == run:
                break
            if part.is_symlink():
                raise ComparisonError("symlink in retained evidence")
        if not item.is_file():
            raise ComparisonError("missing retained evidence: " + str(rel))
        stat = item.stat()
        identity = (stat.st_dev, stat.st_ino)
        if identity in identities:
            raise ComparisonError("aliased evidence files")
        identities.add(identity)
    return run, identities


def verify(first, second, *, comparator=compare):
    a, a_ids = _inventory(first)
    b, b_ids = _inventory(second)
    if a == b or a.is_relative_to(b) or b.is_relative_to(a) or a_ids & b_ids:
        raise ComparisonError("run trees must be distinct and share no evidence files")
    result = comparator(a, b)
    verified = (
        result.get("status") == "matched"
        and result.get("source_separated") is True
        and result.get("same_physical_ev") is False
        and result.get("g5_full_acceptance") is False
        and result.get("g6_independent_ev_acceptance") is False
        and result.get("compared_components") == sorted(RUNTIME_FILES)
        and all(result.get(k) == [] for k in (
            "stream_mismatches", "record_count_mismatches", "provenance_mismatches"))
    )
    return {
        "schema_version": "healthcar.g5_saved_receipt.v1",
        "status": "verified_scoped_engineering_reproducibility" if verified else "not_verified",
        "scope": "two_retained_canonical_run_trees_read_only",
        "comparison_status": result.get("status"),
        "verified_components": sorted(RUNTIME_FILES) if verified else [],
        "fresh_archive_replay_performed": False,
        "original_archive_bytes_rechecked": False,
        "independent_execution_identity_proven": False,
        "full_g5_acceptance": False,
        "full_g6_acceptance": False,
        "independent_physical_ev_validation": False,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first", type=Path, required=True)
    parser.add_argument("--second", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        result = verify(args.first, args.second)
    except (ComparisonError, OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "blocked", "error_type": type(exc).__name__,
                          "full_g5_acceptance": False, "full_g6_acceptance": False,
                          "independent_physical_ev_validation": False}))
        return 2
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0 if result["status"] == "verified_scoped_engineering_reproducibility" else 1


if __name__ == "__main__":
    raise SystemExit(main())
