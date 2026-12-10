from copy import deepcopy

import pytest

from healthcar.component_results import adapt_result, TASKS
from healthcar.event_identity import adapt_role_aware
from healthcar.episode_journal import EpisodeJournal, replay_episode_journal


def event(t, review=False, notice=False, available=True, asset="A", version="v1"):
    task = "voltage_monitoring"
    spec = TASKS[task]
    row = {k: getattr(spec, k) for k in ("component", "target", "unit", "horizon_unit", "time_basis", "asset_type")}
    row.update(task=task, asset_id=asset, source_id="source", evidence_domain="synthetic",
               horizon=0, as_of=t, observed=350.0 if available else None,
               estimate=351.0 if available else None, interval=None,
               data_quality=spec.valid_quality if available else "missing_input",
               model="ridge" if available else None, model_version=version if available else None,
               review=review, notification=notice, recommendation="original", fault_probability=None)
    return adapt_result(row)


def test_open_clear_reopen_and_original_flags():
    journal = EpisodeJournal(max_gap=10)
    rows = [event(1, True, True), event(2, True), event(3), event(4), event(5, True)]
    out = [journal.accept(x)[0] for x in rows]
    assert [x["transition"] for x in out] == ["review_opened", "review_continues", "reassessing", "review_closed", "review_opened"]
    assert len({x["episode_id"] for x in out[:4]}) == 1
    assert out[4]["episode_id"] != out[0]["episode_id"]
    assert out[3]["closed_at"] == 4 and not out[3]["episode_open"]
    assert sum(x["original_notification"] for x in out) == 1
    assert all(x["recommendation"] == "original" and x["physical_failure_probability"] is None for x in out)


def test_missing_and_gap_never_imply_recovery():
    j = EpisodeJournal(max_gap=10)
    inputs = [event(1, True), event(2), event(3, available=False), event(4), event(30), event(31), event(32)]
    out = [j.accept(x)[0] for x in inputs]
    assert [x["transition"] for x in out] == ["review_opened", "reassessing", "suspended_unavailable", "reassessing", "suspended_gap", "reassessing", "review_closed"]
    assert all(x["episode_open"] for x in out[:-1])


def test_retry_conflict_and_recovery():
    rows = [event(1, True, True), event(2), event(3)]
    j = EpisodeJournal(max_gap=10)
    first, added = j.accept(rows[0])
    assert added and j.accept(deepcopy(rows[0])) == (first, False)
    first["transition"] = "external mutation"
    with pytest.raises(ValueError):
        j.accept(event(1))
    second, added = j.accept(rows[1])
    assert added and second["sequence"] == 2
    restored, out = replay_episode_journal(rows[:2], max_gap=10)
    assert out[1] == second and j.accept(rows[2]) == restored.accept(rows[2])
    with pytest.raises(ValueError):
        j.accept(rows[0])


@pytest.mark.parametrize("bad", [event(2, asset="B"), event(2, version="v2"), event(0)])
def test_rejection_does_not_advance_journal(bad):
    j = EpisodeJournal(max_gap=10)
    j.accept(event(1, True))
    with pytest.raises(ValueError):
        j.accept(bad)
    assert j.accept(event(2))[0]["sequence"] == 2


@pytest.mark.parametrize("gap", [0, -1, True, float("inf"), float("nan")])
def test_invalid_gap(gap):
    with pytest.raises(ValueError):
        EpisodeJournal(max_gap=gap)


def thermal(t, available):
    task = "coolant_inlet_temperature_monitoring"
    spec = TASKS[task]
    row = {k: getattr(spec, k) for k in ("component", "target", "unit", "horizon_unit", "time_basis", "asset_type")}
    row.update(task=task, asset_id="T", source_id="source", evidence_domain="synthetic",
               horizon=0, as_of=t, observed=20.0 if available else None,
               estimate=21.0 if available else None, interval=None,
               data_quality=spec.valid_quality if available else "missing_input",
               model="ridge" if available else None, model_version="v1" if available else None,
               review=available, notification=False, recommendation="original", fault_probability=None)
    if available:
        row.update(forecast_issued_at="2026-01-01T00:00:00", expected_snapshot_at=t)
    return adapt_role_aware(row)


def test_same_time_thermal_roles_and_reversed_role():
    t = "2026-01-01T00:00:10"
    j = EpisodeJournal(max_gap=10)
    j.accept(thermal(t, True))
    second, added = j.accept(thermal(t, False))
    assert added and second["transition"] == "suspended_unavailable"
    assert j.accept(thermal(t, False)) == (second, False)
    with pytest.raises(ValueError):
        j.accept(thermal(t, True))


def test_gap_cannot_close_even_single_clear_policy():
    j = EpisodeJournal(max_gap=10, clear_after=1)
    j.accept(event(1, True))
    assert j.accept(event(20))[0]["episode_open"]
    assert not j.accept(event(21))[0]["episode_open"]
