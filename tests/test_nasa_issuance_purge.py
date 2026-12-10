import pandas as pd
import pytest
from healthcar.cross_cell_soh import partition_fitting_cells


@pytest.mark.parametrize("horizon", [1, 5, 10])
def test_inner_tuning_origins_follow_training_label_availability(horizon):
    samples = pd.DataFrame([
        {"battery_id": cell, "discharge_index": t, "target_cycle": t+horizon}
        for cell, n in [("A", 160), ("B", 132)] for t in range(6, n-horizon+1)
    ])
    train, tune = partition_fitting_cells(samples)
    for cell, g in samples.groupby("battery_id"):
        tr, tu = train[train.battery_id==cell], tune[tune.battery_id==cell]
        cutoff = tr.target_cycle.max()
        assert tu.discharge_index.min() == cutoff
        assert tu.target_cycle.min() > cutoff
        assert len(g)-len(tr)-len(tu) == horizon-1


def test_insufficient_tuning_after_purge_fails_closed():
    samples = pd.DataFrame([{"battery_id":"A","discharge_index":t,"target_cycle":t+20} for t in range(6,81)])
    with pytest.raises(ValueError, match="Insufficient chronological split"):
        partition_fitting_cells(samples)
