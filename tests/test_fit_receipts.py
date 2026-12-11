import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import Ridge
from healthcar.fit_receipts import fit_with_receipt,verify_artifact,manifest

def frame(group):
    return pd.DataFrame({"group":[group]*3,"origin":[1,2,3],"x":[1.,2.,3.],"y":[2.,4.,6.]})

def fit(tmp_path,tr=None,cal=None,te=None):
    source=tmp_path/"source";source.write_bytes(b"source")
    artifact=tmp_path/"model.joblib"
    r=fit_with_receipt(Ridge(),frame("a") if tr is None else tr,frame("b") if cal is None else cal,frame("c") if te is None else te,
        features=["x"],target="y",key_columns=["group","origin"],group_column="group",artifact_path=artifact,source_path=source,run_id="unit")
    return r,artifact,source

def test_real_fit_and_hash(tmp_path):
    r,a,s=fit(tmp_path)
    assert r["actual_fit_invoked"] and r["roles"]["fit"]["rows"]==3
    assert r["roles"]["fit"]["groups"]==["a"]
    assert not r["scientific_acceptance"] and not r["historical_fit_attested"]
    assert verify_artifact(r,a,s)
    a.write_bytes(b"changed")
    with pytest.raises(ValueError,match="artifact hash"):verify_artifact(r,a,s)

@pytest.mark.parametrize("role",["calibration","test"])
def test_reject_overlap(tmp_path,role):
    with pytest.raises(ValueError,match="group overlap"):
        fit(tmp_path,cal=frame("a") if role=="calibration" else None,te=frame("a") if role=="test" else None)
    assert not (tmp_path/"model.joblib").exists()

@pytest.mark.parametrize("kind",["duplicate","nan","inf","empty"])
def test_reject_bad_rows(tmp_path,kind):
    d=frame("a")
    if kind=="duplicate":d.loc[1,"origin"]=1
    elif kind=="nan":d.loc[1,"x"]=np.nan
    elif kind=="inf":d.loc[1,"y"]=np.inf
    else:d=d.iloc[:0]
    with pytest.raises(ValueError):fit(tmp_path,tr=d)

def test_order_and_values_are_bound():
    d=frame("a")
    def m(x):return manifest(x,["group","origin"],["x"],"y","group")[0]
    orig=m(d);rev=m(d.iloc[::-1])
    assert orig["ordered_keys_sha256"]!=rev["ordered_keys_sha256"]
    assert orig["features_sha256"]!=rev["features_sha256"]
    d.loc[0,"y"]+=1
    assert orig["target_sha256"]!=m(d)["target_sha256"]

def test_source_tampering(tmp_path):
    r,a,s=fit(tmp_path);s.write_bytes(b"other")
    with pytest.raises(ValueError,match="source hash"):verify_artifact(r,a,s)


def test_tuning_partition_guard(tmp_path):
    source=tmp_path/"source";source.write_bytes(b"source")
    kw=dict(features=["x"],target="y",key_columns=["group","origin"],group_column="group",artifact_path=tmp_path/"m.joblib",source_path=source,run_id="four-role")
    with pytest.raises(ValueError,match="group overlap"):
        fit_with_receipt(Ridge(),frame("a"),frame("b"),frame("c"),tuning=frame("b"),**kw)
    r=fit_with_receipt(Ridge(),frame("a"),frame("b"),frame("c"),tuning=frame("d"),**kw)
    assert r["roles"]["tuning"]["groups"]==["d"]
