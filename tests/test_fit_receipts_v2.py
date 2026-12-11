import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import Ridge
from healthcar.fit_receipts_v2 import fit_with_receipt,verify_artifact,manifest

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


@pytest.mark.parametrize("case",["duplicate_columns","empty_features","target_key"])
def test_reject_ambiguous_schema(case):
    d=frame("a")
    keys,features=["group","origin"],["x"]
    if case=="duplicate_columns":
        d=pd.concat([d,d[["x"]]],axis=1)
    elif case=="empty_features":
        features=[]
    else:
        keys.append("y")
    with pytest.raises(ValueError,match="schema|columns"):
        manifest(d,keys,features,"y","group")

def test_manifest_buffers_are_detached():
    d=frame("a")
    _,x,y=manifest(d,["group","origin"],["x"],"y","group")
    x[0,0]=999
    y[0]=999
    assert d.loc[0,"x"]==1 and d.loc[0,"y"]==2

class SourceChangingEstimator:
    def __init__(self,source):self.source=source
    def fit(self,x,y):
        self.source.write_bytes(b"changed")
        return self

class InputChangingEstimator:
    def fit(self,x,y):
        x[0,0]=999
        return self

class RacingEstimator:
    def __init__(self,path):self.path=path
    def fit(self,x,y):
        self.path.write_bytes(b"other writer")
        return self

@pytest.mark.parametrize("case",["source","input","race","dump"])
def test_failed_fit_never_publishes_artifact(tmp_path,monkeypatch,case):
    import healthcar.fit_receipts_v2 as mod
    source=tmp_path/"source";source.write_bytes(b"source")
    artifact=tmp_path/"model.joblib"
    estimator=SourceChangingEstimator(source) if case=="source" else InputChangingEstimator() if case=="input" else RacingEstimator(artifact) if case=="race" else Ridge()
    if case=="dump":
        def fail_dump(estimator,path):
            path.write_bytes(b"partial")
            raise OSError("serialization failed")
        monkeypatch.setattr(mod.joblib,"dump",fail_dump)
    expected=OSError if case in ("race","dump") else ValueError
    with pytest.raises(expected):
        fit_with_receipt(estimator,frame("a"),frame("b"),frame("c"),features=["x"],target="y",key_columns=["group","origin"],group_column="group",artifact_path=artifact,source_path=source,run_id="failure")
    if case=="race":
        assert artifact.read_bytes()==b"other writer"
    else:
        assert not artifact.exists()
    assert not list(tmp_path.glob(".fit-receipt-*"))
