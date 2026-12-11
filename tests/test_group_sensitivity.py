import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from audit_group_sensitivity import summarize

def test_group_exclusion_sensitivity():
    r=summarize('x',['a','b','c'],[1,1,1],[.5,1,1.2],'MAE','asset',[.8,.9,1])
    assert r['gain']==pytest.approx(.1)
    assert r['leave_one_out_gain_min']==pytest.approx(-.1)
    assert r['leave_one_out_gain_max']==pytest.approx(.25)
    assert (r['wins'],r['ties'],r['losses'])==(1,1,1)
    assert r['coverage']['groups_below_nominal_90']==1

@pytest.mark.parametrize('ids,base,selected', [(['a','a','c'],[1]*3,[1]*3),(['a','b','c'],[1,0,1],[1]*3),(['a','b','c'],[1]*3,[1,float('nan'),1])])
def test_invalid_group_metrics_rejected(ids,base,selected):
    with pytest.raises(ValueError):
        summarize('x',ids,base,selected,'MAE','asset')
