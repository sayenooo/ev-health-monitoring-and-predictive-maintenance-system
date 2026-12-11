"""Metadata-only publisher probe. No dataset payloads or scores."""
import json
import urllib.request
from pathlib import Path

URLS = {
    "kaist_pmsm": "https://data.mendeley.com/public-api/datasets/rgn5brrgrn/files?folder_id=root&version=1",
    "estogu_v2": "https://zenodo.org/api/records/18222578",
}
LIMIT = 4 * 1024 * 1024

def fetch(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "HealthCar-academic-metadata-audit/1.0"})
    with urllib.request.urlopen(req, timeout=45) as res:
        raw = res.read(LIMIT + 1)
        if len(raw) > LIMIT:
            raise ValueError("metadata size limit")
        return json.loads(raw), res.status

def summarize(key, data):
    if key == "estogu_v2":
        meta = data["metadata"]
        assert str(data["id"]) == "18222578"
        files = [{"name": x.get("key"), "size": x.get("size"), "checksum": x.get("checksum")} for x in data.get("files", [])]
        return {"version": meta.get("version"), "license": meta.get("license"), "files": files}
    items = data if isinstance(data, list) else data.get("files", data.get("items"))
    if not isinstance(items, list):
        raise ValueError("unexpected publisher inventory schema")
    files = []
    for x in items:
        desc = x.get("content_details") or {}
        files.append({"name": x.get("filename", x.get("name")), "size": x.get("size", desc.get("size")), "checksum": desc.get("sha256_hash", x.get("checksum")), "type": x.get("type")})
    return {"version_requested": 1, "root_entries": files, "recursive_inventory": False}

def main():
    result = {}
    for key, url in URLS.items():
        try:
            data, status = fetch(url)
            result[key] = {"status": "METADATA_READ", "http": status, **summarize(key, data)}
        except Exception as exc:
            result[key] = {"status": "BLOCKED", "error_type": type(exc).__name__, "http": getattr(exc, "code", None)}
    report = {"status": "METADATA_PROBE_ONLY", "sources": result, "raw_payload_read": False, "physical_identity_verified": False, "scientific_acceptance": False}
    print(json.dumps(report, indent=2, sort_keys=True))
    Path("p05_pmsm_metadata_receipt.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    if not any(x["status"] == "METADATA_READ" for x in result.values()):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
