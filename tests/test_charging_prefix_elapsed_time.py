"""A session's features and outcome must not depend on clock representation."""
from datetime import datetime, timedelta, timezone
import importlib.util
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(
        name, ROOT / "components/charging/scripts" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


features = load("charging_prefix_features")
targets = load("charging_prefix_target")
NY = ZoneInfo("America/New_York")


@pytest.mark.parametrize("start", [
    datetime(2026, 3, 8, 6, 55, tzinfo=timezone.utc),
    datetime(2026, 11, 1, 5, 55, tzinfo=timezone.utc),
])
@pytest.mark.parametrize("landmark", [5, 10, 15])
def test_same_session_across_dst_has_identical_features_and_targets(start, landmark):
    def evaluate(zone):
        def t(minutes):
            return (start + timedelta(minutes=minutes)).astimezone(zone)
        readings = [dict(session_id="a", measured_at=t(i), received_at=t(i),
                         current_a=15., voltage_v=350., power_kw=5.25,
                         soc_pct=25.+i) for i in range(landmark+1)]
        # The future sample's local wall clock moves backwards in the fall.
        future = dict(readings[-1], measured_at=t(landmark+1),
                      received_at=t(landmark+1), current_a=999.)
        built = features.build_prefix("a", t(0), t(landmark), True,
                                      readings + [future])
        outcomes = []
        for minute in (landmark, landmark+1, 30, 31):
            completion = dict(session_id="a", start=t(0), end=t(minute),
                              reported_at=t(minute),
                              **{f: int(f == "is_EV_fault") for f in targets.FLAGS})
            outcomes.append(targets.target_at_landmark(
                "a", t(0), t(landmark), True, completion, t(30), t(60)))
        return built, outcomes

    utc = evaluate(timezone.utc)
    assert evaluate(NY) == utc
    assert utc[0]["features"]["sample_count"] == landmark+1
    assert [r["target"] for r in utc[1]] == [None, 1, 1, 0]


def test_future_report_in_repeated_hour_does_not_leak_into_features():
    start = datetime(2026, 11, 1, 5, 10, tzinfo=timezone.utc)
    def t(minutes):
        return (start + timedelta(minutes=minutes)).astimezone(NY)
    rows = [dict(session_id="a", measured_at=t(i), received_at=t(i),
                 current_a=15., voltage_v=350., power_kw=5.25, soc_pct=25.)
            for i in range(6)]
    expected = features.build_prefix("a", t(0), t(5), True, rows)
    # 01:12 EST is 57 minutes after issue at 01:15 EDT, not before it.
    late = dict(rows[2], measured_at=t(62), received_at=t(62), current_a=999.)
    assert features.build_prefix("a", t(0), t(5), True, rows+[late]) == expected


def test_completion_in_repeated_hour_is_not_available_before_receipt():
    start = datetime(2026, 11, 1, 5, 10, tzinfo=timezone.utc)
    def t(minutes):
        return (start + timedelta(minutes=minutes)).astimezone(NY)
    completion = dict(session_id="a", start=t(0), end=t(10), reported_at=t(62),
                      **{f: int(f == "is_EV_fault") for f in targets.FLAGS})
    result = targets.target_at_landmark("a", t(0), t(5), True,
                                        completion, t(30), t(40))
    assert result["target"] is None
    assert result["reason"] == "completion_not_yet_reported"
