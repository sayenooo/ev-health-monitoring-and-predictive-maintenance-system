from pathlib import Path
import sys
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from audit_calce_duplicate_content import table_digest

def test_values_and_order():
    a=pd.DataFrame({"current":[-1.,-2.],"time":[0.,1.]})
    assert table_digest(a)==table_digest(a.copy())
    assert table_digest(a)!=table_digest(a.iloc[::-1])
    b=a.copy()
    b.iloc[0,0]=-3.
    assert table_digest(a)!=table_digest(b)

def test_column_identity():
    a=pd.DataFrame({"current":[-1.]})
    assert table_digest(a)!=table_digest(a.rename(columns={"current":"voltage"}))
