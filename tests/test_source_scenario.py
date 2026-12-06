import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

spec = importlib.util.spec_from_file_location(
    "source_scenario", Path(__file__).resolve().parents[1] / "scripts/run_source_scenario.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def scenario(tmp_path, sources=1):
    for name in ("manifest", "input", "archive"):
        (tmp_path / name).write_text("{}")
    path = tmp_path / "scenario.json"
    path.write_text(json.dumps({
        "schema_version": "healthcar.source_scenario.v1",
        "sources": [{"id": f"source{i}", "adapter": "battery",
                     "manifest": "manifest", "input": "input", "archive": "archive"}
                    for i in range(sources)]}))
    return path


def fake_run(command, **kwargs):
    target = Path(command[-1])
    target.mkdir()
    (target / "summary.json").write_text('{"status":"passed"}')
    (target / "results.jsonl").write_text('{}\n')
    return SimpleNamespace(returncode=0)


def test_success_preserves_source_isolation(tmp_path, monkeypatch):
    monkeypatch.setattr(module.subprocess, "run", fake_run)
    result = module.run(scenario(tmp_path, 2), tmp_path / "out")
    assert result["status"] == "passed"
    assert [s["id"] for s in result["sources"]] == ["source0", "source1"]
    assert result["g5_full_acceptance"] is False
    assert (tmp_path / "out/report.md").exists()


def test_partial_failure_and_fresh_recovery(tmp_path, monkeypatch):
    manifest = scenario(tmp_path, 2)
    def fail_second(command, **kwargs):
        if command[-1].endswith("source1"):
            raise module.subprocess.TimeoutExpired(command, 1)
        return fake_run(command, **kwargs)
    monkeypatch.setattr(module.subprocess, "run", fail_second)
    result = module.run(manifest, tmp_path / "failed")
    assert result["status"] == "failed" and result["do_not_consume"]
    assert len(result["sources"]) == 1
    assert not (tmp_path / "failed/report.md").exists()
    with pytest.raises(FileExistsError):
        module.run(manifest, tmp_path / "failed")
    monkeypatch.setattr(module.subprocess, "run", fake_run)
    assert module.run(manifest, tmp_path / "recovered")["status"] == "passed"


def test_changed_input_blocks_success(tmp_path, monkeypatch):
    def mutate(command, **kwargs):
        (tmp_path / "input").write_text("changed")
        return fake_run(command, **kwargs)
    monkeypatch.setattr(module.subprocess, "run", mutate)
    result = module.run(scenario(tmp_path), tmp_path / "out")
    assert result["status"] == "failed"
    assert "changed" in result["error"]


def test_missing_source_rejected_before_output(tmp_path):
    manifest = scenario(tmp_path)
    (tmp_path / "archive").unlink()
    with pytest.raises(ValueError):
        module.run(manifest, tmp_path / "out")
    assert not (tmp_path / "out").exists()


def test_duplicate_identity_rejected(tmp_path):
    manifest = scenario(tmp_path, 2)
    data = json.loads(manifest.read_text())
    data["sources"][1]["id"] = "source0"
    manifest.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        module.run(manifest, tmp_path / "out")
