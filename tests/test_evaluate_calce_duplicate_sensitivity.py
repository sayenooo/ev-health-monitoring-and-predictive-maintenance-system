from pathlib import Path
import sys
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from evaluate_calce_duplicate_sensitivity import forecasts, metrics

def test_forecast_horizon_and_original_keys():
    d=pd.DataFrame({"battery_id":["CS2-35"]*40,"cycle_number":np.arange(1,41)*2,"discharge_capacity_Ah":np.linspace(1,.8,40)})
    f=forecasts(d,5,3,4)
    assert len(f)==30 and f.origin.iloc[0]==12 and f.target.iloc[0]==22
    cleaned=d.drop(index=[10,11])
    g=forecasts(cleaned,5,3,4)
    assert len(g)==28 and g.target.iloc[0]==26
    assert metrics(g)["n"]==28

def test_future_values_do_not_change_issued_prediction():
    d=pd.DataFrame({"battery_id":["CS2-35"]*40,"cycle_number":np.arange(1,41),"discharge_capacity_Ah":np.linspace(1,.8,40)})
    a=forecasts(d,5,3,4)
    d.loc[20:,"discharge_capacity_Ah"]*=.8
    b=forecasts(d,5,3,4)
    np.testing.assert_array_equal(a.loc[a.origin<=20,"pred"],b.loc[b.origin<=20,"pred"])
