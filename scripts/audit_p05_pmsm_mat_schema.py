"""Inspect a pinned, measured PMSM MAT payload; aggregate schema/QC only."""
import hashlib
import json
import tempfile
import urllib.request
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.io import whosmat, loadmat
from probe_p05_pmsm_alternative import ZENODO, NAME, MD5, LIMIT
from probe_p05_pmsm_metadata import fetch

SHA256 = "84febf7d90621a0875d4f55f3193d9e6206717e2a3874df8223dcd1983ca0bfd"
SIZE = 21868833
NUMERIC = {"double", "single", "int8", "uint8", "int16", "uint16", "int32", "uint32", "int64", "uint64", "logical"}
MAX_VALUES = 20_000_000

def main():
    meta, _ = fetch(ZENODO)
    if str(meta["id"]) != "13889418" or meta["metadata"]["license"]["id"] != "cc-by-4.0":
        raise ValueError("record or license mismatch")
    files = meta["files"]
    names = [x["key"] for x in files]
    if len(names) != len(set(names)):
        raise ValueError("duplicate names")
    entry = next(x for x in files if x["key"] == NAME)
    if entry["size"] != SIZE or entry["checksum"] != "md5:" + MD5 or SIZE > LIMIT:
        raise ValueError("publisher pin mismatch")
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / NAME
        md, sha, size = hashlib.md5(), hashlib.sha256(), 0
        with urllib.request.urlopen(entry["links"]["self"], timeout=60) as res, path.open("wb") as out:
            if res.status != 200:
                raise ValueError("expected complete response")
            while chunk := res.read(1024*1024):
                size += len(chunk)
                if size > SIZE:
                    raise ValueError("oversized payload")
                md.update(chunk); sha.update(chunk); out.write(chunk)
        if (size, md.hexdigest(), sha.hexdigest()) != (SIZE, MD5, SHA256):
            raise ValueError("payload integrity mismatch")
        schema = [{"name": n, "shape": list(s), "class": c} for n,s,c in whosmat(path)]
        numeric = [x for x in schema if x["class"] in NUMERIC]
        total = sum(__import__("math").prod(x["shape"]) for x in numeric)
        if total > MAX_VALUES:
            raise ValueError("numeric value budget exceeded")
        data = loadmat(path, variable_names=[x["name"] for x in numeric], verify_compressed_data_integrity=True) if numeric else {}
        qc = []
        for x in numeric:
            a = data[x["name"]]
            if a.dtype.kind not in "biufc" or list(a.shape) != x["shape"]:
                raise ValueError("numeric schema mismatch")
            finite = int(np.count_nonzero(np.isfinite(a)))
            qc.append({"name": x["name"], "shape": list(a.shape), "dtype": str(a.dtype),
                       "values": int(a.size), "finite": finite, "nonfinite": int(a.size)-finite})
        report = {"status":"PASS_SCHEMA", "record":13889418, "verified_file": NAME,
                  "bytes": size, "sha256":sha.hexdigest(), "publisher_md5": md.hexdigest(),
                  "license":"CC BY 4.0", "record_file_count":len(files),
                  "record_total_bytes":sum(int(x["size"]) for x in files),
                  "extensions":dict(Counter(Path(n).suffix.lower() for n in names)),
                  "publisher_inventory":[{"name":x["key"],"bytes":x["size"],"checksum":x["checksum"]} for x in sorted(files,key=lambda y:y["key"])],
                  "mat_schema":schema,"numeric_qc":qc,"numeric_values":total,
                  "non_numeric_variables_not_parsed":[x["name"] for x in schema if x["class"] not in NUMERIC],
                  "channel_mapping_verified":False,"physical_identity_verified":False,"scientific_acceptance":False}
        raw = json.dumps(report,indent=2,sort_keys=True)
        Path("p05_pmsm_schema_receipt.json").write_text(raw+"\n")
        print(raw,flush=True)

if __name__ == "__main__":
    main()
