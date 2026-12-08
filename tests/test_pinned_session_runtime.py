from pathlib import Path
import sys
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from read_pinned_charging_sessions import decode_pinned_sessions
from read_pinned_charging_grid import _hybrid
from verify_pinned_session_runtime import compare


def test_unapproved_parquet_rejected():
    with pytest.raises(ValueError,match='unapproved'):
        decode_pinned_sessions(b'PAR1'+b'\x00'*26634445+b'PAR1')


def test_rle_limit():
    assert _hybrid(bytes([6,1]),1,3,3).tolist()==[1,1,1]
    with pytest.raises(ValueError,match='width/count'):
        _hybrid(bytes([6,1]),1,4,3)


def test_result_numeric_and_semantic_gate():
    compare({'prob':0.5+1e-10,'decision':True},{'prob':0.5,'decision':True})
    with pytest.raises(ValueError,match='numeric'):
        compare({'prob':0.6},{'prob':0.5})
    with pytest.raises(ValueError,match='metadata'):
        compare({'decision':False},{'decision':True})
    with pytest.raises(ValueError,match='fields'):
        compare({'prob':0.5},{'prob':0.5,'decision':True})
