import json
from pathlib import Path
import sys

import pytest

SCRIPTS=Path(__file__).resolve().parents[1]/"scripts"
sys.path.insert(0,str(SCRIPTS))
try:
    import run_healthcar_final as final
finally:
    sys.path.remove(str(SCRIPTS))


def test_bridge_missing_receipt(tmp_path):
    root=tmp_path/"workflow"
    root.mkdir()
    out=tmp_path/"bridge"
    with pytest.raises(FileNotFoundError):
        final.bridge(root,out)
    assert not out.exists()


def test_bridge_rejects_failed_receipt(tmp_path):
    root=tmp_path/"workflow"
    root.mkdir()
    (root/"workflows.json").write_text('{"status":"failed"}')
    out=tmp_path/"bridge"
    with pytest.raises(ValueError,match="completed pinned"):
        final.bridge(root,out)
    assert not out.exists()


def test_runner_stage_failure_never_publishes(tmp_path,monkeypatch):
    packages=tmp_path/"packages"
    packages.mkdir()
    out=tmp_path/"run"
    def fail(*a,**k):
        raise RuntimeError("injected archive error")
    monkeypatch.setattr(final,"verify",fail)
    with pytest.raises(RuntimeError,match="injected"):
        final.run(packages,out)
    assert not (out/"summary.json").exists()


def test_runner_order_and_final_receipt(tmp_path,monkeypatch):
    packages=tmp_path/"packages"
    packages.mkdir()
    calls=[]
    def verify(p,w,r,workers):
        calls.append("verify")
        w.mkdir()
        (w/"workflows.json").write_text("{}")
    def bridge(w,o,r):
        calls.append("bridge")
        o.mkdir()
        (o/"summary.json").write_text("{}")
    def audit(b,j,r):
        calls.append("journals")
        j.mkdir()
        (j/"summary.json").write_text("{}")
        return dict(status="passed",totals=final.unified.PINNED,journals=22)
    monkeypatch.setattr(final,"verify",verify)
    monkeypatch.setattr(final,"bridge",bridge)
    monkeypatch.setattr(final.unified,"audit",audit)
    out=tmp_path/"run"
    result=final.run(packages,out)
    assert calls==["verify","bridge","journals"]
    assert result["journal_receipt"]=="journals/summary.json"
    assert result["full_g6_acceptance"] is False
    assert json.loads((out/"summary.json").read_text())==result
    with pytest.raises(ValueError):
        final.run(packages,out)
