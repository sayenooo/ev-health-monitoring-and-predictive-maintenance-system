"""Orchestration checks using real child processes with controlled stage fixtures."""
from pathlib import Path
import sys

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import replay_g5_research_workflows as workflow

STAGES = [
    ("source", "replay_verified_source_sessions.py"),
    ("nasa_soh", "run_iteration16_online_soh.py"),
    ("charging", "run_g5_charging_focused.py"),
    ("report", "report_g5_workflows.py"),
]


def build_stages(tmp_path, monkeypatch, failure_stage=None, failure_kind=None):
    root = tmp_path / "code"
    scripts = root / "scripts"
    scripts.mkdir(parents=True, exist_ok=True)
    for stage, filename in STAGES:
        code = """import pathlib, sys, time
print("stage started", flush=True)
if "--output" in sys.argv:
    path = pathlib.Path(sys.argv[sys.argv.index("--output") + 1])
    path.write_text('{"fixture": "controlled orchestration"}')
"""
        if stage == failure_stage:
            code += "sys.exit(17)\n" if failure_kind == "exit" else "time.sleep(60)\n"
        (scripts / filename).write_text(code)
    monkeypatch.setattr(workflow, "ROOT", root)


@pytest.mark.parametrize("stage", [stage for stage, _ in STAGES])
@pytest.mark.parametrize("failure", ["exit", "timeout"])
def test_failure_stops_publication_and_fresh_recovery(tmp_path, monkeypatch, stage, failure):
    build_stages(tmp_path, monkeypatch, stage, failure)
    packages = tmp_path / "packages"
    packages.mkdir()
    failed = tmp_path / "failed"
    with pytest.raises(RuntimeError, match=stage):
        workflow.replay(packages, failed, timeout=1)
    assert not (failed / "workflows.json").exists()
    stage_names = [name for name, _ in STAGES]
    expected_logs = {name + ".log" for name in stage_names[:stage_names.index(stage) + 1]}
    assert {path.name for path in failed.glob("*.log")} == expected_logs
    assert "stage started" in (failed / (stage + ".log")).read_text()
    before = {path.name: path.read_bytes() for path in failed.iterdir()}
    with pytest.raises(FileExistsError):
        workflow.replay(packages, failed)
    assert before == {path.name: path.read_bytes() for path in failed.iterdir()}

    build_stages(tmp_path, monkeypatch)
    first = workflow.replay(packages, tmp_path / "recovered", timeout=5)
    second = workflow.replay(packages, tmp_path / "repeated", timeout=5)
    assert first.read_bytes() == second.read_bytes()
    assert not first.with_suffix(".json.partial").exists()


@pytest.mark.parametrize("timeout", [0, -1, 1801, True, 1.5])
def test_timeout_validation_before_output(tmp_path, timeout):
    output = tmp_path / "output"
    with pytest.raises(ValueError, match="timeout"):
        workflow.replay(tmp_path, output, timeout=timeout)
    assert not output.exists()

@pytest.mark.skipif(sys.platform == "win32", reason="POSIX process-group check")
def test_timeout_stops_nested_adapter(tmp_path, monkeypatch):
    import time
    build_stages(tmp_path, monkeypatch)
    marker = tmp_path / "late_child_write"
    child = f"import time; from pathlib import Path; time.sleep(2); Path({str(marker)!r}).touch()"
    script = workflow.ROOT / "scripts" / STAGES[0][1]
    script.write_text(
        "import subprocess, sys, time\n"
        f"subprocess.Popen([sys.executable, '-c', {child!r}])\n"
        "time.sleep(60)\n"
    )
    with pytest.raises(RuntimeError, match="timed out"):
        workflow.replay(tmp_path, tmp_path / "failed_nested", timeout=1)
    time.sleep(1.5)
    assert not marker.exists()
