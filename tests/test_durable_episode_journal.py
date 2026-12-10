import importlib.util
import json
from pathlib import Path
import sqlite3

import pytest

from healthcar.durable_episode_journal import append_batch
from healthcar.episode_journal import replay_episode_journal
from healthcar.component_results import adapt_result, TASKS

spec = importlib.util.spec_from_file_location("bmw_episode_audit", Path(__file__).resolve().parents[1] / "scripts/audit_bmw_episode_journal.py")
audit_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit_module)


def row(t, trip="TripA01", review=False, available=True):
    task = "voltage_monitoring"
    s = TASKS[task]
    raw = {k: getattr(s, k) for k in ("component", "target", "unit", "horizon_unit", "time_basis", "asset_type")}
    raw.update(task=task, asset_id="BMW", source_id="BMW_PRIMARY_"+trip, evidence_domain="synthetic",
               horizon=0, as_of=t, observed=350 if available else None, estimate=351 if available else None,
               interval=None, data_quality=s.valid_quality if available else "missing_input",
               model="ridge" if available else None, model_version="v1" if available else None,
               review=review, notification=review, recommendation="original", fault_probability=None)
    return adapt_result(raw)


def test_durable_replay_retry_and_rollback(tmp_path):
    p = tmp_path / "journal.sqlite"
    rows = [row(0, review=True), row(10), row(20, available=False), row(30), row(40)]
    policy = dict(max_gap=10)
    prefix = append_batch(p, rows[:2], **policy)
    with pytest.raises(ValueError):
        append_batch(p, [rows[2], rows[0]], **policy)
    assert append_batch(p, [], **policy) == prefix
    full = append_batch(p, rows[2:], **policy)
    assert full == replay_episode_journal(rows, **policy)[1]
    assert append_batch(p, [rows[-1]], **policy) == full
    with pytest.raises(ValueError):
        append_batch(p, [], max_gap=20)


def test_tampered_output_rejected(tmp_path):
    p = tmp_path / "journal.sqlite"
    append_batch(p, [row(0)], max_gap=10)
    with sqlite3.connect(p) as db:
        db.execute("UPDATE events SET output='{}'")
    with pytest.raises(ValueError):
        append_batch(p, [row(10)], max_gap=10)


def fixture(root):
    root.mkdir()
    refs, sources = {}, []
    for trip in audit_module.TRIPS:
        d = root / trip
        d.mkdir()
        content = "\n".join(json.dumps(x) for x in [row(0,trip,True),row(10,trip),row(30,trip),row(40,trip),row(50,trip)])+"\n"
        p = d / audit_module.FILENAME
        p.write_text(content)
        refs[trip] = audit_module.digest(p.read_bytes())
        sources.append(dict(id=trip, adapter="battery_electrical", streams={audit_module.FILENAME:refs[trip]}))
    (root/"summary.json").write_text(json.dumps(dict(schema_version="healthcar.source_scenario_result.v1",status="passed",do_not_consume=False,sources=sources)))
    reference = root.parent/"reference.json"
    reference.write_text(json.dumps({"streams":refs}))
    return reference


def test_eight_trip_sidecar_synthetic(tmp_path):
    root = tmp_path/"input"
    ref = fixture(root)
    out = tmp_path/"output"
    result = audit_module.audit(root,out,ref)
    assert result["records"] == 40 and len(result["trips"]) == 8
    assert all(x["rollback_exercised"] for x in result["trips"])
    assert all(x["transitions"]["suspended_gap"] == 1 for x in result["trips"])
    assert all(x["original_notifications"] == 1 for x in result["trips"])
    assert json.loads((out/"summary.json").read_text()) == result


def test_corrupt_input_blocks_output(tmp_path):
    root = tmp_path/"input"
    ref = fixture(root)
    (root/audit_module.TRIPS[-1]/audit_module.FILENAME).write_text("corrupt")
    out = tmp_path/"output"
    with pytest.raises(ValueError,match="hash mismatch"):
        audit_module.audit(root,out,ref)
    assert not out.exists()
