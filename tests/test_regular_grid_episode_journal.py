import importlib.util
import json
from pathlib import Path
import sys

import pytest

from healthcar.component_results import TASKS, adapt_result

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
try:
    import audit_regular_grid_episode_journal as audit
finally:
    sys.path.remove(str(SCRIPTS))


def fixture(root):
    root.mkdir()
    refs, sources = {}, []
    for name, (filename, tasks, _, asset, fixed, _) in audit.CONFIG.items():
        d = root/name
        d.mkdir()
        source = fixed or "OSF94gkc:" + "a"*64
        times = ["2026-01-01T00:00:00","2026-01-01T00:00:10","2026-01-01T00:00:20"] if name == "thermal" else [.1,.2,.3]
        rows = []
        for i,t in enumerate(times):
            for task,horizon in sorted(tasks):
                s = TASKS[task]
                raw = {k:getattr(s,k) for k in ("component","target","unit","horizon_unit","time_basis","asset_type")}
                raw.update(task=task, asset_id=asset, source_id=source, evidence_domain="synthetic",
                           horizon=horizon, as_of=t, observed=20 if s.observation_role=="current_measurement" else None,
                           estimate=21, interval=None, data_quality=s.valid_quality, model="ridge",model_version="v1",
                           review=i==0, notification=i==0, recommendation="original",fault_probability=None)
                rows.append(adapt_result(raw))
        raw = ("\n".join(json.dumps(x) for x in rows)+"\n").encode()
        (d/filename).write_bytes(raw)
        refs[name]=audit.digest(raw)
        r=dict(status="passed",result_jsonl_sha256=refs[name],normalized_results=len(rows),
               completed_snapshots=len(times),source_id=source)
        if name=="thermal":
            r.update(asset_id="CUP2",session_id="CUP2_00305")
        else:
            r.update(trial_id="cf63023d81cb5eab")
        sources.append(dict(id=name,adapter=name,streams={filename:refs[name]},receipt=r))
    (root/"summary.json").write_text(json.dumps(dict(schema_version="healthcar.source_scenario_result.v1",status="passed",do_not_consume=False,sources=sources)))
    ref=root.parent/"reference.json"
    ref.write_text(json.dumps(dict(streams=refs)))
    return ref


def test_six_separate_journals(tmp_path):
    root=tmp_path/"input"
    ref=fixture(root)
    out=tmp_path/"out"
    result=audit.audit(root,out,ref)
    assert result["records"]==18 and len(result["groups"])==6
    assert all(g["transitions"]=={"review_opened":1,"reassessing":1,"review_closed":1} for g in result["groups"])
    assert all(g["rollback_exercised"] and g["original_notifications"]==1 for g in result["groups"])
    assert len(list(out.glob("*.sqlite")))==6


def test_missing_horizon_is_rejected(tmp_path):
    root=tmp_path/"input"
    fixture(root)
    rows=[json.loads(l) for l in (root/"thermal"/audit.CONFIG["thermal"][0]).read_text().splitlines()]
    with pytest.raises(ValueError,match="snapshot clocks"):
        audit.group_rows(rows[:-1],"thermal","TUM_UDS_CUP2_00305")


def test_corrupt_archive_rejected_before_output(tmp_path):
    root=tmp_path/"input"
    ref=fixture(root)
    (root/"charging"/audit.CONFIG["charging"][0]).write_text("corrupt")
    out=tmp_path/"out"
    with pytest.raises(ValueError,match="hash mismatch"):
        audit.audit(root,out,ref)
    assert not out.exists()
