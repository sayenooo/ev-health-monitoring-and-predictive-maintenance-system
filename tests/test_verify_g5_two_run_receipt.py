"""The receipt gate must pass before retained run trees are read."""

import json

import pytest

from test_verify_g5_saved_receipt import matched, tree
from verify_g5_two_run_receipt import EXPECTED_RECEIPT, ComparisonError, main, reattest
from verify_g5_saved_receipt import verify


def write_summary(output_root, **overrides):
    (output_root / "two_run_summary.json").write_text(
        json.dumps({**EXPECTED_RECEIPT, **overrides}), encoding="utf-8"
    )


@pytest.mark.parametrize("overrides", [
    {"runs_completed": True},
    {"runs_completed": 2.0},
    {"do_not_consume": 0},
    {"error_type": "historical"},
    {"g6_independent_ev_acceptance": True},
])
def test_rejects_invalid_summary_before_comparison(tmp_path, overrides):
    write_summary(tmp_path, **overrides)

    def unexpected(*_):
        pytest.fail("retained runs were accessed before accepting the receipt")

    with pytest.raises(ComparisonError):
        reattest(tmp_path, verify_runs=unexpected)


def test_reuses_tree_verifier(tmp_path):
    write_summary(tmp_path)
    first = tree(tmp_path / "original_run_1")
    second = tree(tmp_path / "original_run_2")

    def verify_runs(a, b):
        assert (a, b) == (first, second)
        return verify(a, b, comparator=matched)

    result = reattest(tmp_path, verify_runs=verify_runs)
    assert result["two_run_summary_checked"] is True
    assert result["do_not_consume"] is False
    assert result["independent_physical_ev_validation"] is False


def test_matched_summary_alone_is_blocked(tmp_path, capsys):
    write_summary(tmp_path)
    assert main(["--output-root", str(tmp_path)]) == 2
    assert json.loads(capsys.readouterr().out)["do_not_consume"] is True
