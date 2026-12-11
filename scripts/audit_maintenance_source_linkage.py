"""Bounded primary CSV audit: no data publication or predictive scoring."""
import csv
import hashlib
import io
import json
from urllib.parse import urlparse
from urllib.request import Request, urlopen

DATASET = "r98g7g6k5t"
API = f"https://data.mendeley.com/public-api/datasets/{DATASET}/files?folder_id=root&version=1"
LIMIT = 20 * 1024 * 1024

def get(url, limit=LIMIT):
    if urlparse(url).scheme != "https":
        raise ValueError("HTTPS required")
    req = Request(url, headers={"User-Agent": "HealthCar-academic-source-audit/1.0", "Accept": "*/*"})
    with urlopen(req, timeout=90) as response:
        payload = response.read(limit + 1)
        if len(payload) > limit:
            raise ValueError("download exceeds cap")
        return payload

def parse_csv(payload):
    reader = csv.DictReader(io.StringIO(payload.decode("utf-8-sig")))
    if not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames)):
        raise ValueError("invalid CSV schema")
    rows = list(reader)
    if any(None in row or any(v is None for v in row.values()) for row in rows):
        raise ValueError("invalid CSV row width")
    return reader.fieldnames, rows

def ids(rows, key):
    return {row[key].strip() for row in rows if row[key].strip()}

def audit(fleet, events):
    fields_f, rows_f = parse_csv(fleet)
    fields_e, rows_e = parse_csv(events)
    for fields in (fields_f, fields_e):
        if not {"vehicle_id", "model_id"}.issubset(fields):
            raise ValueError("missing declared linkage columns")
    a, b = ids(rows_f, "vehicle_id"), ids(rows_e, "vehicle_id")
    c, d = ids(rows_f, "model_id"), ids(rows_e, "model_id")
    return {
        "fleet_rows": len(rows_f), "event_rows": len(rows_e),
        "fleet_columns": fields_f, "event_columns": fields_e,
        "fleet_unique_vehicle_keys": len(a), "event_unique_vehicle_keys": len(b),
        "exact_vehicle_key_intersection": len(a & b),
        "fleet_unique_model_keys": len(c), "event_unique_model_keys": len(d),
        "exact_model_key_intersection": len(c & d),
        "fleet_missing_vehicle_key_rows": sum(not x["vehicle_id"].strip() for x in rows_f),
        "event_missing_vehicle_key_rows": sum(not x["vehicle_id"].strip() for x in rows_e),
        "physical_identity_verified": False, "pre_event_telemetry_verified": False,
        "admitted": False,
    }

def main():
    # Test the central gate before network access: matching model keys do not match physical vehicles.
    demo = audit(b"vehicle_id,model_id\nA,M\n", b"vehicle_id,model_id\nB,M\n")
    assert demo["exact_vehicle_key_intersection"] == 0 and demo["exact_model_key_intersection"] == 1 and not demo["admitted"]
    meta = json.loads(get(API, 2 * 1024 * 1024))
    if isinstance(meta, dict):
        meta = meta.get("files", meta.get("data"))
    if not isinstance(meta, list):
        raise ValueError("unrecognized publisher metadata format")
    files = {}
    receipts = {}
    for name in ("vehicle_fleet.csv", "fault_events.csv"):
        matches = [x for x in meta if x.get("filename", x.get("name")) == name]
        if len(matches) != 1:
            raise ValueError("required source member missing or ambiguous: " + name)
        item = matches[0]
        details = item.get("content_details") or {}
        url = details.get("download_url") or item.get("download_url")
        if not isinstance(url, str):
            raise ValueError("publisher download URL missing")
        payload = get(url)
        files[name] = payload
        receipts[name] = {"bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}
    result = audit(files["vehicle_fleet.csv"], files["fault_events.csv"])
    print(json.dumps({"doi": "10.17632/r98g7g6k5t.1", "scope": "primary CSV linkage audit only", "files": receipts, "audit": result}, sort_keys=True))

if __name__ == "__main__":
    main()
