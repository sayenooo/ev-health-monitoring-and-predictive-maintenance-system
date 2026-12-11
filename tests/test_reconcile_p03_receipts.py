import sys
from pathlib import Path
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from reconcile_p03_receipts import ROOT,PINS,load,reconcile,run

def test_retained_receipts():
    r=run()
    assert r["calce_cycles"]==5662 and r["calce_counter_within_1mAh"]==5661
    assert r["calce_pooled_counter_mae_ah"]==pytest.approx(.000008747950241358572)
    assert r["calce_retained_rows"]==1755993 and r["nasa_cycles"]==636
    assert not r["raw_data_replayed"] and not r["scientific_acceptance"]

@pytest.mark.parametrize("which",["archive","rows","scope","duplicate_cell","nasa"])
def test_inconsistent_receipt_rejected(which):
    a=[load(ROOT,p,h) for p,h in PINS.items()]
    if which=="archive":a[0]["cells"][0]["archive_sha256"]="0"*64
    if which=="rows":a[1]["cell_counts"]["33"]["rows"]+=1
    if which=="scope":a[4]["results"][0]["receipt"]["physical_identity_adjudicated"]=True
    if which=="duplicate_cell":a[0]["cells"][0]=a[0]["cells"][1]
    if which=="nasa":a[2]["source_publisher_zip_verified"]=True
    with pytest.raises(ValueError):reconcile(*a)

def test_pin_rejects_mutation(tmp_path):
    p=next(iter(PINS));dest=tmp_path/p;dest.parent.mkdir(parents=True)
    dest.write_bytes((ROOT/p).read_bytes()+b" ")
    with pytest.raises(ValueError,match="pin mismatch"):load(tmp_path,p,PINS[p])
