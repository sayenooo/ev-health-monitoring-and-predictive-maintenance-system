import importlib.util
from pathlib import Path
import copy
import pytest

spec = importlib.util.spec_from_file_location("receipt_check", Path(__file__).resolve().parents[1] / "scripts" / "validate_evbattery_overlap_receipts.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def fixture(name):
    count = m.EXPECTED[name]
    return dict(status="EXACT_SCREEN_ONLY", candidate=name, candidate_released_ids=count,
                candidate_snippets=472829 if count == 198 else 629121,
                sources=[dict(source=s, released_ids=ids, scanned_snippets=n,
                              exact_reuse_pairs=0, candidate_ids_with_reuse=0,
                              matching_window_pair_occurrences=0)
                         for s, (ids, n) in m.SOURCES.items()],
                candidate_ids_with_any_exact_reuse=0, candidate_ids_without_exact_reuse=count,
                **{key: False for key in m.FALSE_FLAGS})

def test_no_exact_match_still_not_independence():
    result = m.combine(fixture("battery_dataset1.tar.gz"), fixture("battery_dataset2.tar.gz"))
    assert result["candidate_archive_ids_without_exact_reuse"] == 415
    assert not result["scientific_acceptance"]
    assert not result["physical_independence_verified"]

def test_union_across_source_counts():
    a = fixture("battery_dataset1.tar.gz")
    for row in a["sources"][:2]:
        row.update(exact_reuse_pairs=1, candidate_ids_with_reuse=1, matching_window_pair_occurrences=5)
    a.update(candidate_ids_with_any_exact_reuse=1, candidate_ids_without_exact_reuse=216)
    m.validate(a, a["candidate"])
    a.update(candidate_ids_with_any_exact_reuse=3, candidate_ids_without_exact_reuse=214)
    with pytest.raises(ValueError, match="union"):
        m.validate(a, a["candidate"])

@pytest.mark.parametrize("change", ["missing_source", "wrong_count", "false_acceptance", "wrong_dataset2_count"])
def test_invalid_receipt_rejected(change):
    a = fixture("battery_dataset2.tar.gz")
    if change == "missing_source":
        a["sources"].pop()
    elif change == "wrong_count":
        a["sources"][0]["scanned_snippets"] -= 1
    elif change == "false_acceptance":
        a["scientific_acceptance"] = True
    else:
        a["candidate_snippets"] -= 1
    with pytest.raises(ValueError):
        m.validate(a, a["candidate"])
