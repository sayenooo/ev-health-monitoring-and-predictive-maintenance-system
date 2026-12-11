"""Bounded central-directory audit of KAIST archives; no waveform extraction."""
import json
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse
from audit_cao_remote_inventory import RemoteZip
from probe_p05_pmsm_metadata import fetch, URLS

PINS = {
    "1.0kW.zip": (1770529702, "9fe55dbea173d7fd380789bedf85b42133828e1b3881322aa536e7d710fe748c"),
    "1.5kW.zip": (2542593919, "2150f5fab9b9eb757ff3700675d8c028cac9a2db7d00dba0994276924fdf9852"),
    "3.0kW.zip": (2660440511, "dcffc2475afedef8d65609f90c4f8df43c77a7bd73907f035cd8d55adf8fad28"),
}

def inspect(entry):
    name = entry.get("filename", entry.get("name"))
    desc = entry["content_details"]
    size, checksum = PINS[name]
    if int(entry.get("size", desc.get("size"))) != size or desc.get("sha256_hash") != checksum:
        raise ValueError("publisher pin mismatch")
    url = desc["download_url"]
    if urlparse(url).scheme != "https":
        raise ValueError("expected HTTPS publisher download")
    stream = RemoteZip(url, size, budget=4*1024*1024)
    with zipfile.ZipFile(stream) as z:
        members = [x for x in z.infolist() if not x.is_dir()]
        names = [x.filename for x in members]
        if len(names) != len(set(names)) or any(PurePosixPath(n).is_absolute() or ".." in PurePosixPath(n).parts for n in names):
            raise ValueError("unsafe or duplicate path")
        groups = Counter(str(PurePosixPath(n).parent) for n in names)
        return dict(name=name, publisher_size=size, publisher_sha256=checksum,
                    range_bytes=stream.downloaded, members=len(members),
                    extensions=dict(Counter(PurePosixPath(n).suffix.lower() for n in names)),
                    top_level=dict(Counter(PurePosixPath(n).parts[0] for n in names)),
                    folder_counts=dict(groups), uncompressed_bytes=sum(x.file_size for x in members),
                    example_names=sorted(names)[:12], full_archive_verified=False)

def main():
    data, _ = fetch(URLS["kaist_pmsm"])
    entries = data if isinstance(data, list) else data.get("files", data.get("items"))
    by_name = {x.get("filename", x.get("name")): x for x in entries}
    if set(by_name) != set(PINS) or len(entries) != len(PINS):
        raise ValueError("unexpected publisher archive inventory")
    results, errors = [], []
    for name in PINS:
        try:
            results.append(inspect(by_name[name]))
        except Exception as exc:
            errors.append(dict(name=name, error_type=type(exc).__name__, http=getattr(exc, "code", None)))
    report = dict(status="PASS_INVENTORY" if not errors else "BLOCKED_OR_PARTIAL",
                  archives=results, errors=errors, raw_waveforms_read=False,
                  physical_identity_verified=False, scientific_acceptance=False)
    text = json.dumps(report, indent=2, sort_keys=True)
    Path("p05_kaist_zip_inventory.json").write_text(text+"\n")
    print(text, flush=True)
    if errors:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
