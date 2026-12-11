"""Reviewed continuity must never exempt a path without exact byte evidence."""
from pathlib import Path
import runpy

AUDIT = Path(__file__).resolve().parents[1] / "scripts/audit_defense_replay_continuity.py"


def test_reviewed_continuity_rejects_other_changes():
    mod = runpy.run_path(str(AUDIT))
    check = mod["reviewed_escape_change"]
    base = mod["REPLAY_BASE"]
    path = mod["REVIEWED_PATH"]
    before = {path: "100644 blob " + mod["REVIEWED_OLD"]}
    after = {path: "100644 blob " + mod["REVIEWED_NEW"]}
    assert not check("wrong-base", before, after, [], [path])
    assert not check(base, before, after, ["removed.py"], [path])
    assert not check(base, before, after, [], [path, "other.py"])
    assert not check(base, before, {path: "100644 blob " + "0" * 40}, [], [path])
    assert not check(base, before, {path: "100755 blob " + mod["REVIEWED_NEW"]}, [], [path])
    assert not check(base, before, after, [], [])


def test_reviewed_continuity_verifies_actual_source_bytes(monkeypatch):
    mod = runpy.run_path(str(AUDIT))
    check = mod["reviewed_escape_change"]
    path = mod["REVIEWED_PATH"]
    fixed = (AUDIT.parents[1] / path).read_bytes()
    escape = bytes([92, 96])
    original = fixed.replace(bytes([92]) + escape, escape)
    old = mod["REVIEWED_OLD"]
    new = mod["REVIEWED_NEW"]
    before = {path: "100644 blob " + old}
    after = {path: "100644 blob " + new}
    blobs = {old: original, new: fixed}
    monkeypatch.setitem(check.__globals__, "git", lambda *args: blobs[args[-1]])
    assert check(mod["REPLAY_BASE"], before, after, [], [path])
    blobs[new] += b"# unreviewed change"
    assert not check(mod["REPLAY_BASE"], before, after, [], [path])
