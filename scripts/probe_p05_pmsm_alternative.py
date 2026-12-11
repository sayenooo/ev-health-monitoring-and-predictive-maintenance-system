"""Probe KAIST V5 and acquire one publisher-pinned auxiliary PMSM MAT file."""
import hashlib
import json
import tempfile
import urllib.request
from pathlib import Path
from probe_p05_pmsm_metadata import fetch

KAIST_V5 = "https://data.mendeley.com/public-api/datasets/rgn5brrgrn/files?folder_id=root&version=5"
ZENODO = "https://zenodo.org/api/records/13889418"
NAME = "spd10-5000rpm_flt0z_0NM.mat"
MD5 = "68c12378db1a4c1f8b9599a3d370a4bd"
LIMIT = 32 * 1024 * 1024

def v5():
    data, http = fetch(KAIST_V5)
    items = data if isinstance(data, list) else data.get("files", data.get("items"))
    if not isinstance(items, list) or not items:
        raise ValueError("empty or invalid V5 inventory")
    return {"http": http, "entries": [{"name": x.get("filename", x.get("name")), "size": x.get("size", (x.get("content_details") or {}).get("size")), "sha256": (x.get("content_details") or {}).get("sha256_hash")} for x in items], "payload_verified": False}

def acquire():
    meta, _ = fetch(ZENODO)
    if str(meta["id"]) != "13889418":
        raise ValueError("record mismatch")
    files = meta.get("files", [])
    entry = next(x for x in files if x["key"] == NAME)
    size = int(entry["size"])
    if entry["checksum"] != "md5:" + MD5 or not 0 < size <= LIMIT:
        raise ValueError("publisher pin mismatch or size limit")
    sha, md = hashlib.sha256(), hashlib.md5()
    count = 0
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / NAME
        with urllib.request.urlopen(entry["links"]["self"], timeout=60) as res, path.open("wb") as out:
            if res.status != 200:
                raise ValueError("unexpected full-body HTTP status")
            while chunk := res.read(1024*1024):
                count += len(chunk)
                if count > size:
                    raise ValueError("oversized response")
                sha.update(chunk); md.update(chunk); out.write(chunk)
        if count != size or md.hexdigest() != MD5:
            raise ValueError("archive integrity mismatch")
        with path.open("rb") as f:
            header = f.read(128)
        # Inventory only; never interpret MATLAB objects or execute untrusted code.
        return {"record": 13889418, "license": meta["metadata"].get("license"), "file": NAME,
                "bytes": count, "publisher_md5": MD5, "sha256": sha.hexdigest(),
                "matlab_header": header.startswith(b"MATLAB"), "file_count_in_record": len(files),
                "raw_payload_verified": True, "signals_parsed": False}

def main():
    result = {"scientific_acceptance": False, "physical_identity_verified": False}
    for name, fn in (("kaist_v5", v5), ("zenodo_auxiliary", acquire)):
        try:
            result[name] = {"status": "PASS", **fn()}
        except Exception as exc:
            result[name] = {"status": "BLOCKED", "error_type": type(exc).__name__, "http": getattr(exc, "code", None)}
    raw = json.dumps(result, indent=2, sort_keys=True)
    print(raw, flush=True)
    Path("p05_pmsm_alternative_receipt.json").write_text(raw+"\n")
    if result["zenodo_auxiliary"]["status"] != "PASS":
        raise SystemExit(1)

if __name__ == "__main__":
    main()
