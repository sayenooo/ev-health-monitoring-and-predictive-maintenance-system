import importlib.util
import json
from pathlib import Path
import shutil
import sys

import pytest

HERE=Path(__file__).resolve().parent
SCRIPTS=HERE.parent/"scripts"
sys.path.insert(0,str(SCRIPTS))
try:
    import audit_unified_episode_journals as unified
finally:
    sys.path.remove(str(SCRIPTS))


def module(filename):
    spec=importlib.util.spec_from_file_location("fixture_"+filename,HERE/(filename+".py"))
    obj=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


def fixture(tmp):
    root=tmp/"all-input"
    root.mkdir()
    refs,sources={},[]
    for i,name in enumerate(["test_durable_episode_journal","test_regular_grid_episode_journal",
                             "test_sparse_episode_history"]):
        parent=tmp/str(i)
        parent.mkdir()
        source=parent/"input"
        ref=module(name).fixture(source)
        refs.update(json.loads(ref.read_text())["streams"])
        sources.extend(json.loads((source/"summary.json").read_text())["sources"])
        for item in source.iterdir():
            if item.is_dir():
                shutil.copytree(item,root/item.name)
    (root/"summary.json").write_text(json.dumps(dict(schema_version="healthcar.source_scenario_result.v1",
                     status="passed",do_not_consume=False,sources=sources)))
    ref=tmp/"combined-reference.json"
    ref.write_text(json.dumps(dict(streams=refs)))
    return root,ref


def test_unified_all_sources(tmp_path):
    root,ref=fixture(tmp_path)
    out=tmp_path/"output"
    report=unified.audit(root,out,ref)
    assert report["source_streams"]==18 and report["journals"]==22
    assert report["totals"]["records"]==94
    assert report["totals"]["original_reviews"]==23
    assert report["totals"]["original_notifications"]==23
    assert set(report["components"])=={"battery","thermal","charging","motor","inverter"}
    assert len(list(out.rglob("*.sqlite")))==22
    assert json.loads((out/"summary.json").read_text())==report
    with pytest.raises(FileExistsError):
        unified.audit(root,out,ref)


def test_late_corruption_blocks_any_output(tmp_path):
    root,ref=fixture(tmp_path)
    (root/"inverter"/unified.sparse.CONFIG["inverter"][1]).write_text("bad")
    out=tmp_path/"output"
    with pytest.raises(ValueError,match="pinned stream hash"):
        unified.audit(root,out,ref)
    assert not out.exists()


def test_failure_does_not_publish_success(tmp_path,monkeypatch):
    root,ref=fixture(tmp_path)
    out=tmp_path/"output"
    original=unified.sparse.audit
    def fail(*args,**kwargs):
        raise RuntimeError("injected stage failure")
    monkeypatch.setattr(unified.sparse,"audit",fail)
    with pytest.raises(RuntimeError,match="injected"):
        unified.audit(root,out,ref)
    assert not (out/"summary.json").exists()
    assert (out/"battery"/"summary.json").exists()
    monkeypatch.setattr(unified.sparse,"audit",original)
    recovered=unified.audit(root,tmp_path/"recovered",ref)
    assert recovered["journals"]==22 and recovered["totals"]["records"]==94
