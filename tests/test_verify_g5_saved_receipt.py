"""F11 wrapper checks; canonical evidence validation belongs to the comparator tests."""
import os
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from verify_g5_saved_receipt import verify, main, RUNTIME_FILES, ComparisonError


def tree(root):
    for rel in (
        "summary.json", "component_run/summary.json", "runtime_report/summary.json",
        *(str(Path("component_run") / name) for name in RUNTIME_FILES.values()),
    ):
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("fixture only\n", encoding="utf-8")
    return root


def matched(*args):
    return dict(status="matched", source_separated=True, same_physical_ev=False,
                g5_full_acceptance=False, g6_independent_ev_acceptance=False,
                compared_components=sorted(RUNTIME_FILES), stream_mismatches=[],
                record_count_mismatches=[], provenance_mismatches=[])


def test_verified_scope(tmp_path):
    result = verify(tree(tmp_path / "a"), tree(tmp_path / "b"), comparator=matched)
    assert result["status"] == "verified_scoped_engineering_reproducibility"
    assert result["original_archive_bytes_rechecked"] is False
    assert result["independent_execution_identity_proven"] is False
    assert result["full_g5_acceptance"] is False
    assert result["full_g6_acceptance"] is False


def test_reject_same_tree(tmp_path):
    a = tree(tmp_path / "a")
    with pytest.raises(ComparisonError):
        verify(a, a, comparator=matched)


def test_reject_missing(tmp_path):
    a, b = tree(tmp_path / "a"), tree(tmp_path / "b")
    (b / "summary.json").unlink()
    with pytest.raises(ComparisonError):
        verify(a, b, comparator=matched)


def test_reject_shared_hardlink(tmp_path):
    a, b = tree(tmp_path / "a"), tree(tmp_path / "b")
    (b / "summary.json").unlink()
    try:
        os.link(a / "summary.json", b / "summary.json")
    except OSError:
        pytest.skip("hard links unavailable")
    with pytest.raises(ComparisonError):
        verify(a, b, comparator=matched)


def test_reject_symlink(tmp_path):
    a, b = tree(tmp_path / "a"), tree(tmp_path / "b")
    (b / "summary.json").unlink()
    try:
        (b / "summary.json").symlink_to(a / "summary.json")
    except OSError:
        pytest.skip("symlinks unavailable")
    with pytest.raises(ComparisonError):
        verify(a, b, comparator=matched)


@pytest.mark.parametrize("patch", [
    {"status": "different"}, {"status": "incomparable"},
    {"g5_full_acceptance": True}, {"g6_independent_ev_acceptance": True}, {"stream_mismatches": ["battery"]},
    {"provenance_mismatches": ["python"]}, {"compared_components": []},
])
def test_no_false_pass(tmp_path, patch):
    a, b = tree(tmp_path / "a"), tree(tmp_path / "b")
    assert verify(a, b, comparator=lambda *_: {**matched(), **patch})["status"] == "not_verified"


def test_cli_missing_blocked(tmp_path, capsys):
    assert main(["--first", str(tmp_path / "a"), "--second", str(tmp_path / "b")]) == 2
    assert '"status": "blocked"' in capsys.readouterr().out
