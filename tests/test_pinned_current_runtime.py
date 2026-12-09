from pathlib import Path
import sys
import numpy as np
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from verify_pinned_current_runtime import CheckedBatchPredictor, F

class Model:
    def predict(self,x):return x.sum(axis=1)

def test_checked_batch_exact_features_and_order():
    x=np.arange(3*len(F),dtype=float).reshape(3,len(F));p=CheckedBatchPredictor(Model(),x)
    with pytest.raises(ValueError,match='feature mismatch'):p.predict(x[1:2])
    assert p.i==0
    for row in x:np.testing.assert_array_equal(p.predict(row.reshape(1,-1)),Model().predict(row.reshape(1,-1)))
    assert p.i==len(x)
    with pytest.raises(ValueError,match='feature mismatch'):p.predict(x[:1])

def test_nonfinite_batch_rejected():
    class Bad:
        def predict(self,x):return np.full(len(x),np.nan)
    with pytest.raises(ValueError,match='bad batch output'):CheckedBatchPredictor(Bad(),np.zeros((1,len(F))))

def test_empty_batch_never_calls_model():
    class NoCall:
        def predict(self,x):raise AssertionError('unexpected model call')
    p=CheckedBatchPredictor(NoCall(),[])
    assert p.i==len(p.x)==0
    with pytest.raises(ValueError,match='feature mismatch'):p.predict(np.zeros((1,len(F))))
