"""Check a retained two-run receipt and its Windows or Linux replay trees."""

import argparse
import json
import os
from pathlib import Path
import stat

from verify_g5_saved_receipt import verify
from healthcar.g5_reproducibility import ComparisonError, read_json_file


EXPECTED_RECEIPT = {
    "schema_version": "healthcar.g5_two_source_replays.v1",
    "status": "matched",
    "stage": "both_original_five_archive_replays_and_byte_comparison",
    "scope": "two_original_source_separated_research_replays",
    "runs_completed": 2,
    "do_not_consume": False,
    "source_separated": True,
    "scoped_g6_reproducibility": True,
    "g5_full_acceptance": False,
    "g6_independent_ev_acceptance": False,
    "independent_physical_ev_fault_validation": False,
}
FAILED_MARKERS = {"failed_run", "error_type", "error"}
VERIFIED = "verified_scoped_engineering_reproducibility"


def is_junction(path):
    # pathlib exposes is_junction starting in Python 3.12.
    if os.name != "nt":
        return False
    try:
        return path.lstat().st_reparse_tag == stat.IO_REPARSE_TAG_MOUNT_POINT
    except FileNotFoundError:
        return False


def reattest(output_root, *, verify_runs=verify):
    root = Path(output_root).absolute()
    if any(path.is_symlink() or is_junction(path) for path in (root, *root.parents)):
        raise ComparisonError("unsafe receipt directory")
    receipt = read_json_file(root / "two_run_summary.json")
    if FAILED_MARKERS.intersection(receipt):
        raise ComparisonError("receipt retains failed-run markers")
    for field, expected in EXPECTED_RECEIPT.items():
        actual = receipt.get(field)
        if type(actual) is not type(expected) or actual != expected:
            raise ComparisonError(f"invalid receipt field: {field}")
    first, second = (root / f"original_run_{index}" for index in (1, 2))
    for run in (first, second):
        if any(is_junction(path) for path in (run, run / "component_run", run / "runtime_report")):
            raise ComparisonError("unsafe run junction")
    result = verify_runs(first, second)
    return {
        **result,
        "two_run_summary_checked": True,
        "do_not_consume": result["status"] != VERIFIED,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        result = reattest(args.output_root)
    except (ComparisonError, OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({
            "status": "blocked",
            "do_not_consume": True,
            "error_type": type(exc).__name__,
            "full_g5_acceptance": False,
            "full_g6_acceptance": False,
            "independent_physical_ev_validation": False,
        }))
        return 2
    print(json.dumps(result, indent=2, allow_nan=False))
    return 1 if result["do_not_consume"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
