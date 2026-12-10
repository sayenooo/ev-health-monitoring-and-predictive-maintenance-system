import json
from pathlib import Path
import sqlite3
import sys

import pytest

from healthcar.component_results import TASKS, adapt_result
from healthcar.durable_sparse_journal import append_sparse_batch
from healthcar.warning_replay import WarningTracker

SCRIPTS=Path(__file__).resolve().parents[1]/"scripts"
sys.path.insert(0,str(SCRIPTS))
try:
    import audit_sparse_episode_history as audit
finally:
    sys.path.remove(str(SCRIPTS))


def event(name, task, i, review=False):
    _,_,_,component,asset,tasks=audit.CONFIG[name]
    horizon,basis=tasks[task]
    spec=TASKS[task]
    raw={k:getattr(spec,k) for k in ("component","target","unit","horizon_unit","time_basis","asset_type")}
    stamp=f"2026-01-01T00:00:{i:02d}" if basis=="source_measurement_datetime" else i*10
    raw.update(task=task,asset_id=asset,source_id="member_"+str(i),evidence_domain="synthetic",
               horizon=horizon,as_of=stamp,observed=1 if spec.observation_role=="current_measurement" else None,
               estimate="damaged_state" if spec.kind=="current_classification" else 2,
               interval=None,data_quality=spec.valid_quality,model="frozen",model_version="v1",
               review=review,notification=review,recommendation="original",fault_probability=None)
    return adapt_result(raw)


def test_sparse_retry_rollback_and_tamper(tmp_path):
    path=tmp_path/"db.sqlite"
    rows=[event("motor","bearing_condition_monitoring",i,i==0) for i in range(4)]
    prefix=append_sparse_batch(path,rows[:2])
    with pytest.raises(ValueError):
        append_sparse_batch(path,[rows[2],rows[0]])
    assert append_sparse_batch(path,[])==prefix
    out=append_sparse_batch(path,rows[2:])
    tracker=WarningTracker("sparse")
    assert out==[tracker.accept(r) for r in rows]
    assert append_sparse_batch(path,[rows[-1]])==out
    assert all(x["episode"] is None and x["open"] is None for x in out)
    with sqlite3.connect(path) as db:
        db.execute("UPDATE sparse_events SET output='{}' WHERE seq=1")
    with pytest.raises(ValueError,match="stored sparse"):
        append_sparse_batch(path,[])


def fixture(root):
    root.mkdir()
    refs,sources={},[]
    for name,(adapter,filename,hash_key,_,_,tasks) in audit.CONFIG.items():
        d=root/name
        d.mkdir()
        rows=[event(name,task,i,i==0) for i in range(4) for task in sorted(tasks)]
        raw=("\n".join(json.dumps(x) for x in rows)+"\n").encode()
        (d/filename).write_bytes(raw)
        refs[name]=audit.digest(raw)
        receipt={"status":"passed",hash_key:refs[name],"records":len(rows)}
        if name in audit.BEARINGS:
            receipt.update(bearing_id=name,forecast_policy="persistence")
        elif name=="motor":
            receipt.update(bearing_id="K001")
        else:
            receipt.update(device_id="Device2",session_id="Device2  1",results=len(rows))
        sources.append(dict(id=name,adapter=adapter,streams={filename:refs[name]},receipt=receipt))
    (root/"summary.json").write_text(json.dumps(dict(schema_version="healthcar.source_scenario_result.v1",status="passed",do_not_consume=False,sources=sources)))
    ref=root.parent/"ref.json"
    ref.write_text(json.dumps(dict(streams=refs)))
    return ref


def test_eight_sparse_histories(tmp_path):
    root=tmp_path/"input"
    ref=fixture(root)
    out=tmp_path/"output"
    report=audit.audit(root,out,ref)
    assert report["records"]==36 and len(report["sources"])==8
    assert all(x["rollback_exercised"] for x in report["sources"])
    assert all(set(x["transitions"]) <= {"review_observed","no_review_observed","unavailable"} for x in report["sources"])


def test_bad_hash_preflight(tmp_path):
    root=tmp_path/"input"
    ref=fixture(root)
    (root/"inverter"/audit.CONFIG["inverter"][1]).write_text("bad")
    out=tmp_path/"output"
    with pytest.raises(ValueError,match="hash mismatch"):
        audit.audit(root,out,ref)
    assert not out.exists()
