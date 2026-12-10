import json
import sys
from pathlib import Path
import pandas as pd
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"components/battery/ev_validation/scripts"))
from strict_calibration_v14 import PROTOCOL, build_plan, load_roles, partition, inner_roles, keys


def test_actual_strict_calibration_roles():
    p=json.loads(PROTOCOL.read_text())
    plan=list(build_plan(p,load_roles(p)))
    assert len(plan)==15
    assert sum(len(row[-1]) for row in plan)==60
    assert sum(len(row[3]) for row in plan)==417
    for _,_,dev,cal,test,inner in plan:
        assert not keys(dev)&(keys(cal)|keys(test))
        for _,*parts in inner:
            assert set.union(*(keys(x) for x in parts))==keys(dev)
            assert not (keys(cal)|keys(test))&set.union(*(keys(x) for x in parts))


def test_role_overlap_fails_closed():
    a=pd.DataFrame({"car":[1,2]})
    b=pd.DataFrame({"car":[2,3]})
    with pytest.raises(ValueError,match="overlapping"):
        partition((a,b),{1,2,3})


def test_insufficient_inner_calibration_fails_closed():
    d=pd.DataFrame({"car":range(15),"label":[0]*10+[1]*5})
    with pytest.raises(ValueError,match="insufficient fit normals"):
        list(inner_roles(d,3,10))
