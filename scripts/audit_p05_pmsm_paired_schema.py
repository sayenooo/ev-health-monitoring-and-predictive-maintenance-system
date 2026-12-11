"""Six publisher-pinned records: matched load pilot, not a trained detector."""
import hashlib
import json
import math
import tempfile
import urllib.request
from pathlib import Path
import numpy as np
from scipy.io import whosmat, loadmat
from probe_p05_pmsm_metadata import fetch
from probe_p05_pmsm_alternative import ZENODO
from audit_p05_pmsm_mat_schema import NUMERIC

# Declared before opening fault signals; source labels are experimental states.
PINS = {
    (0, 0): "68c12378db1a4c1f8b9599a3d370a4bd",
    (0, 1): "bb198e29517117d1c24fc825e6e3554a",
    (20, 0): "2b5e9f199e5ceb3ac76b98242370b2e7",
    (20, 1): "8d7213c6d669df3bbbaedec153e01172",
    (35, 0): "8d6c9e847d6ea60413d5564c52101a77",
    (35, 1): "84534953068705edc83355faf6babc1d",
}
def inspect(entry, pin, torque, state, feature_fn=None):
    size = int(entry["size"])
    if entry["checksum"] != "md5:" + pin or not 0 < size <= 32*1024*1024:
        raise ValueError("publisher pin or budget mismatch")
    md, sha, count = hashlib.md5(), hashlib.sha256(), 0
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "record.mat"
        with urllib.request.urlopen(entry["links"]["self"], timeout=60) as res, path.open("wb") as out:
            if res.status != 200:
                raise ValueError("full body HTTP required")
            while chunk := res.read(1024*1024):
                count += len(chunk)
                if count > size:
                    raise ValueError("size limit")
                md.update(chunk);sha.update(chunk);out.write(chunk)
        if count != size or md.hexdigest() != pin:
            raise ValueError("integrity mismatch")
        schema = [{"name": n,"shape":list(s),"class":c} for n,s,c in whosmat(path)]
        numeric = [x for x in schema if x["class"] in NUMERIC]
        if sum(math.prod(x["shape"]) for x in numeric) > 20_000_000:
            raise ValueError("numeric budget")
        qc = []
        arrays = {}
        if numeric:
            arrays = loadmat(path, variable_names=[x["name"] for x in numeric], verify_compressed_data_integrity=True)
            for x in numeric:
                a = arrays[x["name"]]
                if a.dtype.kind not in "biufc" or list(a.shape) != x["shape"]:
                    raise ValueError("schema mismatch")
                qc.append({"name":x["name"],"values":int(a.size),"finite":int(np.count_nonzero(np.isfinite(a)))})
        result = {"file":entry["key"],"load_nm":torque,"shorted_turns":state,"bytes":count,"md5":md.hexdigest(),"sha256":sha.hexdigest(),"schema":schema,"qc":qc}
        if feature_fn is not None:
            result["features"] = feature_fn(arrays)
        return result

def main():
    meta,_ = fetch(ZENODO)
    if str(meta["id"]) != "13889418" or meta["metadata"]["license"]["id"] != "cc-by-4.0":
        raise ValueError("source identity/license")
    entries = {x["key"]:x for x in meta["files"]}
    rows, errors = [], []
    for (torque,state),pin in PINS.items():
        name = f"spd10-5000rpm_flt{'0z' if state==0 else '1zu'}_{torque}NM.mat"
        try:
            rows.append(inspect(entries[name],pin,torque,state))
        except Exception as exc:
            errors.append({"file":name,"error_type":type(exc).__name__,"http":getattr(exc,"code",None)})
    result = {"status":"PASS_PAIRED_SCHEMA" if not errors else "PARTIAL_OR_BLOCKED",
              "records":rows,"errors":errors,"matched_loads":sum(sum(x["load_nm"]==v for x in rows)==2 for v in (0,20,35)),
              "source_sample_rate_hz":10000,"physical_motor_count_publisher":1,
              "channel_mapping_verified":False,"model_fit":False,"scientific_acceptance":False}
    text = json.dumps(result,indent=2,sort_keys=True)
    Path("p05_pmsm_paired_schema.json").write_text(text+"\n")
    print(text,flush=True)
    if errors:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
