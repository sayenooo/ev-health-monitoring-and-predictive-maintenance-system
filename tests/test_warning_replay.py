import pytest
from healthcar.warning_replay import WarningTracker


def event(t, review=False, notification=False, available=True, asset="A", source="S", version="v1", horizon=0):
    return {"identity": {"component":"battery", "asset_id":asset, "source_id":source,
                          "asset_type":"road_ev", "evidence_domain":"synthetic"},
            "timing":{"as_of":t,"time_basis":"trip_elapsed_seconds"},
            "prediction":{"target":"voltage","unit":"V","horizon":horizon,"horizon_unit":"seconds"},
            "task":"voltage_monitoring", "status":"available" if available else "unavailable",
            "unavailable_reason":None if available else "missing_input", "model":{"version":version if available else None},
            "decision":{"review":review,"notification":notification,"recommendation":"Original advice"},
            "physical_failure_probability":None}


def test_sparse_no_episode_inference():
    t = WarningTracker()
    a,b,c = [t.accept(x) for x in (event(1,True,True),event(2),event(100))]
    assert a['transition']=='review_observed' and a['original_notification']
    assert all(x['episode'] is None and x['open'] is None for x in (a,b,c))
    assert t.counts['original_notifications']==1


def test_lifecycle():
    t=WarningTracker('illustrative_contiguous')
    events=[event(1,available=False),event(2,True),event(3,True,True),event(4,available=False),event(5),event(6,True),event(7),event(8),event(9,True)]
    out=[t.accept(x) for x in events]
    assert [x['transition'] for x in out]==['unavailable','review_opened','review_continues','suspended_unavailable','reassessing','review_continues','reassessing','review_closed','review_opened']
    assert out[3]['open'] and not out[7]['open'] and out[8]['episode']==2
    assert all(x['recommendation']=='Original advice' and x['physical_failure_probability'] is None for x in out)


def test_missing_resets_clear():
    t=WarningTracker('illustrative_contiguous')
    for x in [event(1,True),event(2),event(3,available=False)]: t.accept(x)
    assert t.accept(event(4))['transition']=='reassessing'
    assert t.accept(event(5))['transition']=='review_closed'


@pytest.mark.parametrize('change',[{'asset':'B'},{'source':'T'},{'horizon':1}])
def test_isolation(change):
    t=WarningTracker('illustrative_contiguous');t.accept(event(1,True))
    assert t.accept(event(1,**change))['transition']=='no_review'
    assert t.accept(event(2))['transition']=='reassessing'


@pytest.mark.parametrize('bad',[event(1),event(0),event(None),event(2,notification=True),event(2,review=True,available=False),event(2,version='v2')])
def test_reject_without_state_change(bad):
    t=WarningTracker('illustrative_contiguous');t.accept(event(1,True));before=t.counts.copy()
    with pytest.raises(ValueError):t.accept(bad)
    assert t.counts==before and t.accept(event(2))['transition']=='reassessing'


@pytest.mark.parametrize('mode,clear',[('bad',2),('sparse',0),('sparse',True),('sparse',101)])
def test_bad_policy(mode,clear):
    with pytest.raises(ValueError):WarningTracker(mode,clear)


def test_sparse_model_switch_retains_original_records():
    t=WarningTracker();t.accept(event(1,True))
    assert t.accept(event(2,version='v2'))['model_version']=='v2'
