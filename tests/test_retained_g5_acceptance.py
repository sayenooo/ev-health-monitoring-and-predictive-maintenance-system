"""Test the retained receipt consistency audit and fail-closed scope."""
import importlib.util
import json
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("g5_receipt_audit", ROOT / "scripts/audit_retained_g5_acceptance.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def test_current_receipts():
    r = mod.audit(ROOT)
    assert r["source_streams"] == 18
    assert r["source_records"] == 10957
    assert r["source_available"] == 10729
    assert len(r["receipt_files_sha256"]) == 11
    assert r["full_g5_acceptance"] is False
    assert r["full_g6_acceptance"] is False
    assert r["legacy_windows_009_reattested"] is False
    assert r["fresh_archive_replay_performed"] is False


@pytest.mark.parametrize("name,key,value", [
    ("combined_workflows_replay.json", "full_g5_acceptance", True),
    ("combined_workflow_timing.json", "charging_runtime_rows", 1),
    ("expanded_scenario_timeout.json", "aggregate_report_published_on_failure", True),
    ("full_companion_fault_recovery.json", "final_report_absent_after_failure", False),
    ("combined_workflows_replay.json", "charging_runtime_sha256", "0" * 64),
])
def test_inconsistent_receipt_rejected(tmp_path, name, key, value):
    dest = tmp_path / mod.REL
    shutil.copytree(ROOT / mod.REL, dest)
    file = dest / name
    data = json.loads(file.read_text(encoding="utf-8"))
    data[key] = value
    file.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError):
        mod.audit(tmp_path)
