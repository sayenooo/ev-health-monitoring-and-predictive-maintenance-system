from pathlib import Path
import sys
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from audit_tuning_selection import check

def test_gate_uses_only_tuning():
    rows=[dict(model='base',tune='1',test='10',selected='True'),dict(model='ml',tune='.96',test='0',selected='False')]
    result=check(rows,[],'tune',baseline=['base'],minimum=.05)
    assert result['selected']=={'base':1}
    rows[0]['selected']='False';rows[1]['selected']='True'
    with pytest.raises(ValueError,match='selection mismatch'):
        check(rows,[],'tune',baseline=['base'],minimum=.05)
