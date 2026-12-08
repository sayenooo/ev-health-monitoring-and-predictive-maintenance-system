import importlib.util
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

spec = importlib.util.spec_from_file_location("audit_drift_calibration", Path(__file__).resolve().parents[1] / "scripts/audit_drift_calibration.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
radius, forecasts, causal_radii = mod.radius, mod.forecasts, mod.causal_radii


def test_finite_rank_and_invalid_inputs():
    assert radius(np.arange(1,31)) == 28
    for invalid in ([], [1], [1]*29+[float('nan')], [-1]*30):
        with pytest.raises(ValueError):
            radius(invalid)


def test_delayed_feedback_uses_matured_targets_only():
    frame = pd.DataFrame({'origin_cycle': np.arange(6,106), 'target_cycle': np.arange(11,111), 'pred': 90., 'actual': 89.})
    bands = causal_radii(frame, 7.)
    assert (bands[:34] == 7.).all()
    assert (bands[34:] == 1.).all()
    altered = frame.copy()
    altered.loc[altered.target_cycle > 60, 'actual'] = 10.
    np.testing.assert_array_equal(causal_radii(altered,7.)[frame.origin_cycle<=60],bands[frame.origin_cycle<=60])


def test_history_and_forecast_causality():
    data = pd.DataFrame({'discharge_index':np.arange(1,101),'capacity_ah':np.linspace(2.,1.5,100)})
    original = forecasts(data, 10)
    changed = data.copy(); changed.loc[changed.discharge_index>50,'capacity_ah'] *= .9
    np.testing.assert_array_equal(forecasts(changed,10).pred[original.origin_cycle<=50],original.pred[original.origin_cycle<=50])
    with pytest.raises(ValueError):
        forecasts(data.drop(index=12),10)
