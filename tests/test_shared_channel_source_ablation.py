import json
from pathlib import Path
import sys
import pytest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"components/battery/ev_validation/scripts"))
import shared_channel_source_ablation as m

def test_real_feature_schema():
    data,views=m.load_development()
    assert len(data)==347
    assert len(views["historical_324_diagnostic_only"])==324
    safe=views["shared_288_candidate"]
    assert len(safe)==288
    assert all(n.split("__")[1]!="volt" for n in safe)
    with pytest.raises(ValueError):
        m.contracts(views["historical_324_diagnostic_only"][:-1]+["median__label__mean"])

@pytest.mark.parametrize("held",m.BRANDS)
def test_source_calibration_roles(held):
    data,_=m.load_development()
    fit,cal,test=m.roles(data,held)
    assert set(test.profile)=={held}
    assert held not in set(fit.profile)|set(cal.profile)
    assert set(fit.index).isdisjoint(cal.index)
    assert set(cal.label)=={0}
    assert len(fit)+len(cal)+len(test)==347
