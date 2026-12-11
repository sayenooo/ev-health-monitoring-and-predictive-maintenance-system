import importlib.util
import json
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("landmark", ROOT / "scripts/evaluate_charging_landmark_baseline.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
PROTOCOL = json.loads(m.PROTOCOL.read_text())


def row(start, duration, technical):
    start = pd.Timestamp(start)
    flag = "is_EV_fault" if technical else "is_user_stop"
    return {"Start Time": start, "End Time": start + pd.Timedelta(minutes=duration),
            **{f: int(f == flag) for f in m.FLAGS}}


def data():
    return pd.DataFrame([row("2020-12-01", 5, True), row("2020-12-02", 20, True),
                         row("2020-12-03", 40, False), row("2021-07-02", 20, True),
                         row("2021-07-03", 40, False)])


def test_future_outcomes_and_boundary_do_not_change_fit():
    d = data()
    before = m.fit_baseline(m.prepare(d), PROTOCOL)
    d.loc[3:, "is_EV_fault"] = 0
    d.loc[3:, "is_user_stop"] = 1
    d = pd.concat([d, pd.DataFrame([row("2020-12-31 23:50", 20, True)])])
    assert m.fit_baseline(m.prepare(d), PROTOCOL) == before
    assert before["0"]["n"] == 3
    assert before["5"]["n"] == 2  # terminal exactly at issue excluded
    assert before["5"]["probability"] == 0.5


def test_matched_population_and_no_discrimination_claim():
    r = m.evaluate(data(), PROTOCOL)
    assert r["test"][0]["test_n"] == 2
    assert r["test"][0]["brier"] == .25
    assert r["test"][0]["roc_auc"] == .5
    assert r["scientific_acceptance"] is False
    assert r["model_promoted"] is False


def test_unknown_activity_abstains():
    params = m.fit_baseline(m.prepare(data()), PROTOCOL)
    for active in (None, False, 1, "yes"):
        assert m.forecast(params, 5, active)["probability"] is None
    for minute in (5, 10, 15):
        r = m.forecast(params, minute, True)
        assert r["remaining_horizon_s"] == (30-minute)*60
        assert r["probability"] == .5 and not r["deployment_authorized"]
    with pytest.raises(ValueError):
        m.forecast(params, 6, True)


def test_invalid_outcomes_and_empty_fit_rejected():
    d = data()
    d.loc[0, "is_full_charge"] = 1
    with pytest.raises(ValueError):
        m.evaluate(d, PROTOCOL)
    with pytest.raises(ValueError):
        m.evaluate(data().iloc[3:], PROTOCOL)


def test_target_end_at_horizon_and_after():
    d = pd.concat([data().iloc[:3], pd.DataFrame([
        row("2021-07-02", 30, True), row("2021-07-03", 31, True),
        row("2021-07-04", 5, True), row("2021-07-05", 40, False)])])
    r = m.evaluate(d, PROTOCOL)["test"][0]
    assert r["test_n"] == 3 and r["test_positives"] == 1
    assert r["excluded_ended_sessions"] == 1
