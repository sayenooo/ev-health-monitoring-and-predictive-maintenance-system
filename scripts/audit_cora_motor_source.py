"""CORA data2500: primary publisher inventory and bounded raw-signal QC, no scoring."""
import csv
import hashlib
import io
import json
import math
import re
from collections import Counter
from urllib.request import Request, urlopen

ROOT = "https://dataverse.csuc.cat/api/"
DOI = "10.34810/DATA2500"
TARGETS = ("H_F50_T_VX_1", "BD_F50_T_VX_1", "H_F50_T_C1_1", "BD_F50_T_C1_1")

def fetch(url, cap):
    req = Request(url, headers={"User-Agent": "HealthCar academic source audit"})
    with urlopen(req, timeout=90) as response:
        data = response.read(cap + 1)
    if len(data) > cap:
        raise ValueError("bounded payload exceeded")
    return data

def numeric_inventory(data):
    rows = cells = finite = other = 0
    text = data.decode("utf-8-sig")
    reader = csv.reader(io.StringIO(text), delimiter="\t" if "\t" in text[:1000] else (";" if ";" in text[:1000] else ","))
    for row in reader:
        if not row:
            continue
        rows += 1
        for item in row:
            cells += 1
            try:
                value = float(item.strip())
            except ValueError:
                other += 1
            else:
                finite += int(math.isfinite(value))
    return {"rows": rows, "cells": cells, "finite_numeric_cells": finite, "non_numeric_cells": other,
            "nonfinite_numeric_cells": cells - finite - other}

def main():
    result = numeric_inventory(b"1,2\n3,NaN\n")
    assert result["rows"] == 2 and result["finite_numeric_cells"] == 3 and result["nonfinite_numeric_cells"] == 1
    assert numeric_inventory(b"1\t2\n3\t4\n")["finite_numeric_cells"] == 4
    d = json.loads(fetch(ROOT + "datasets/:persistentId/?persistentId=doi:" + DOI, 20*1024*1024))["data"]
    v = d["latestVersion"]
    files = v["files"]
    groups = Counter()
    samples = {}
    byname = {}
    candidate_inventory = []
    def normalized(name):
        return re.sub(r"[^A-Z0-9]", "", name.rsplit(".", 1)[0].upper())
    for f in files:
        x = f["dataFile"]
        name = x["filename"]
        groups[name.rsplit(".", 1)[-1].lower()] += 1
        for alias in {name, x.get("originalFileName") or name}:
            byname.setdefault(normalized(alias), {})[x["id"]] = f
        if "F50" in name.upper() and any(k in name.upper() for k in ("VX", "C1")):
            if len(candidate_inventory) < 80:
                candidate_inventory.append({"name": name, "original_name": x.get("originalFileName"),
                    "directory": f.get("directoryLabel"), "bytes": x.get("filesize"),
                    "id": x["id"]})
    for stem in TARGETS:
        candidates = [f for f in byname.get(normalized(stem), {}).values()
                      if f["dataFile"]["filename"].lower().endswith((".csv", ".tab"))]
        if len(candidates) != 1:
            samples[stem] = {"status": "MISSING_OR_AMBIGUOUS", "matches": len(candidates)}
            continue
        f = candidates[0]
        x = f["dataFile"]
        size = x["filesize"]
        if f.get("restricted") or size > 10*1024*1024:
            samples[stem] = {"status": "RESTRICTED_OR_OVER_BUDGET"}
            continue
        checksum = x.get("checksum", {})
        alg = checksum.get("type", "").lower().replace("-", "")
        if alg not in ("md5", "sha1", "sha256"):
            samples[stem] = {"status": "UNSUPPORTED_CHECKSUM"}
            continue
        # Dataverse may add a header or transform an ingested file. The metadata
        # checksum can identify the original representation, not the default TAB.
        # Cap both representations independently, then verify bytes; never waive hash.
        attempts = []
        verified = None
        for representation, suffix in (("original", "?format=original"), ("default", "")):
            try:
                data = fetch(ROOT + "access/datafile/" + str(x["id"]) + suffix, 10*1024*1024)
                digest = hashlib.new(alg, data).hexdigest()
                attempts.append({"representation": representation, "bytes": len(data),
                    "size_matches": len(data) == size, "checksum_matches": digest.lower() == checksum["value"].lower()})
                if digest.lower() == checksum["value"].lower():
                    verified = (representation, data)
                    break
            except (OSError, ValueError) as exc:
                attempts.append({"representation": representation, "error_type": type(exc).__name__})
        if verified is None:
            samples[stem] = {"status": "NO_CHECKSUM_MATCH", "file_id": x["id"],
                "publisher_filename": x["filename"], "publisher_declared_bytes": size,
                "publisher_checksum": checksum, "attempts": attempts}
            continue
        representation, data = verified
        samples[stem] = {"status": "VERIFIED", "file_id": x["id"], "bytes": len(data),
                         "publisher_declared_bytes": size, "publisher_checksum": checksum,
                         "sha256": hashlib.sha256(data).hexdigest(), "publisher_filename": x["filename"],
                         "representation": representation, "attempts": attempts,
                         "numeric_inventory": numeric_inventory(data)}
    print(json.dumps({"doi": DOI.lower(), "version": f'{v.get("versionNumber")}.{v.get("versionMinorNumber")}',
        "license": v.get("license"), "file_count": len(files),
        "file_types": dict(groups), "total_declared_bytes": sum(f["dataFile"].get("filesize",0) for f in files),
        "restricted_count": sum(bool(f.get("restricted")) for f in files), "candidate_inventory": candidate_inventory, "samples": samples,
        "verified_sample_count": sum(s["status"] == "VERIFIED" for s in samples.values()),
        "source_domain": "laboratory induced faults", "physical_ev_identity_verified": False,
        "independent_ev_validation": False, "model_scored": False, "raw_payload_retained": False}, sort_keys=True))

if __name__ == "__main__":
    main()
