"""Prospective fit-input and artifact receipts; not historical training attestation.
Only use with trusted locally generated estimator artifacts. Never load arbitrary pickle.
"""
from pathlib import Path
import hashlib,json
import numpy as np
import pandas as pd
import joblib

def digest(path):
    with Path(path).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def require(condition,message):
    if not condition:raise ValueError(message)

def hash_json(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def manifest(frame,key_columns,features,target,group_column):
    require(len(frame)>0,"empty role")
    require(len(set(key_columns))==len(key_columns) and group_column in key_columns,"invalid keys")
    require(len(set(features))==len(features) and target not in features and not set(features)&set(key_columns),"invalid feature schema")
    needed=list(dict.fromkeys([*key_columns,*features,target]))
    require(set(needed)<=set(frame.columns),"missing columns")
    require(not frame[needed].isna().any().any(),"missing inputs")
    require(not frame[list(key_columns)].duplicated().any(),"duplicate keys")
    keys=frame[list(key_columns)].astype(str).values.tolist()
    require(len({tuple(k) for k in keys})==len(keys),"ambiguous serialized keys")
    x=np.ascontiguousarray(frame[list(features)].to_numpy(dtype="<f8"))
    y=np.ascontiguousarray(frame[target].to_numpy(dtype="<f8"))
    require(np.isfinite(x).all() and np.isfinite(y).all(),"nonfinite fit inputs")
    return {"rows":len(frame),"groups":sorted(frame[group_column].astype(str).unique().tolist()),
            "ordered_keys_sha256":hash_json(keys),"features_sha256":hashlib.sha256(x.tobytes()).hexdigest(),
            "target_sha256":hashlib.sha256(y.tobytes()).hexdigest(),
            "feature_columns":list(features),"target_column":target,"key_columns":list(key_columns),
            "numeric_encoding":"little-endian float64, contiguous row-major"},x,y

def fit_with_receipt(estimator,train,calibration,test,*,features,target,key_columns,group_column,artifact_path,source_path,run_id,tuning=None):
    """Pass exactly the hashed numeric arrays to fit. Refuse any declared group overlap."""
    parts={};arrays={}
    frames=[("fit",train),("calibration",calibration),("test",test)]
    if tuning is not None:frames.append(("tuning",tuning))
    for name,frame in frames:
        parts[name],x,y=manifest(frame,key_columns,features,target,group_column)
        arrays[name]=(x,y)
    groups=[set(p["groups"]) for p in parts.values()]
    require(all(not a&b for i,a in enumerate(groups) for b in groups[i+1:]),"group overlap")
    artifact_path=Path(artifact_path)
    require(not artifact_path.exists(),"artifact already exists")
    source_hash=digest(source_path)
    x,y=arrays["fit"]
    # Estimator receives these exact buffers, not the original full table.
    estimator.fit(x,y)
    require(hashlib.sha256(x.tobytes()).hexdigest()==parts["fit"]["features_sha256"] and hashlib.sha256(y.tobytes()).hexdigest()==parts["fit"]["target_sha256"],"estimator mutated fit inputs")
    joblib.dump(estimator,artifact_path)
    require(digest(source_path)==source_hash,"source changed during fit")
    return {"schema":"healthcar.fit-receipt.v1","run_id":str(run_id),"source_sha256":source_hash,
            "estimator_class":type(estimator).__module__+"."+type(estimator).__qualname__,
            "roles":parts,"group_overlap":False,"model_artifact_sha256":digest(artifact_path),
            "actual_fit_invoked":True,"historical_fit_attested":False,"physical_identity_verified":False,
            "scientific_acceptance":False,"deployment_authorized":False}

def verify_artifact(receipt,artifact_path,source_path):
    require(receipt["schema"]=="healthcar.fit-receipt.v1" and receipt["actual_fit_invoked"] is True,"invalid receipt")
    require(digest(artifact_path)==receipt["model_artifact_sha256"],"artifact hash mismatch")
    require(digest(source_path)==receipt["source_sha256"],"source hash mismatch")
    return True
