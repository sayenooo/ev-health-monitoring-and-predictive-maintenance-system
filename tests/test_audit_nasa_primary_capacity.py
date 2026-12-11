import io
from pathlib import Path
import sys
import zipfile
import numpy as np
import pandas as pd
import pytest
from scipy.io import savemat
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import audit_nasa_primary_capacity as m

def mat(cell):
    f=io.BytesIO()
    savemat(f,{cell:{"cycle":np.array([{"type":"charge","data":{"Capacity":99.}},
        {"type":"discharge","data":{"Capacity":1.2345674}},
        {"type":"discharge","data":{"Capacity":1.1}}],dtype=object)}})
    return f.getvalue()

def test_only_discharge_and_order_preserved():
    v,counts=m.extract("B0005",mat("B0005"))
    np.testing.assert_allclose(v,[1.2345674,1.1])
    assert counts=={"charge":1,"discharge":2}

def test_nested_archive_inventory(tmp_path):
    p=tmp_path/"data.zip"
    nested=io.BytesIO()
    with zipfile.ZipFile(nested,"w") as z:
        for c in m.CELLS:z.writestr(c+".mat",mat(c))
    with zipfile.ZipFile(p,"w") as z:z.writestr("selected.zip",nested.getvalue())
    assert set(m.mat_files(p))==set(m.CELLS)

def test_duplicate_refused(tmp_path):
    p=tmp_path/"data.zip"
    with zipfile.ZipFile(p,"w") as z:
        z.writestr("a/B0005.mat",mat("B0005"))
        z.writestr("b/B0005.mat",mat("B0005"))
    with pytest.raises(ValueError,match="duplicate"):m.mat_files(p)

def test_parity_at_recorded_precision():
    ref=pd.read_csv(m.REFERENCE)
    cell="B0005"
    v=ref[ref.battery_id==cell].capacity_ah.to_numpy()
    assert m.compare(cell,v+1e-7,ref)["exact_at_six_decimal_precision"]
    assert not m.compare(cell,v[:-1],ref)["same_count"]
