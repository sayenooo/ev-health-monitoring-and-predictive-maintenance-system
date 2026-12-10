import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from audit_group_boundaries import partition, close


def test_valid_partition():
    partition([['a','b'],['c'],['d']],['a','b','c','d'])


@pytest.mark.parametrize('roles,universe',[
    ([['a','b'],['b','c']],['a','b','c']),
    ([['a','a'],['b']],['a','b']),
    ([['a'],['b']],['a','b','c']),
])
def test_invalid_partition(roles,universe):
    with pytest.raises(ValueError):
        partition(roles,universe)


def test_future_feature_drift_rejected():
    with pytest.raises(ValueError,match='feature drift'):
        close([1.,2.],[1.,3.],'feature drift')
