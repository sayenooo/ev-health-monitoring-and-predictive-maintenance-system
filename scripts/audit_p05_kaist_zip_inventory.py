"""Bounded central-directory audit of KAIST archives; no waveform extraction."""
import json
import urllib.request
import urllib.error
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

def range_diagnostic(url, size):
    """Probe header and ZIP tail, retaining status without reading full bodies."""
    report = []
    for start, end in ((0, 15), (size - 65557, size - 1)):
        expected = f"bytes {start}-{end}/{size}"
        item = {"start": start, "end": end, "expected_content_range": expected}
        req = urllib.request.Request(url, headers={"Range": f"bytes={start}-{end}", "Accept-Encoding": "identity", "Cache-Control": "no-cache"})
        try:
            with urllib.request.urlopen(req, timeout=45) as res:
                item.update(http=res.status, content_range=res.headers.get("Content-Range"),
                            accept_ranges=res.headers.get("Accept-Ranges"), content_type=res.headers.get("Content-Type"),
                            content_length=res.headers.get("Content-Length"))
                if res.status == 206 and res.headers.get("Content-Range") == expected:
                    data = res.read(end-start+2)
                    item.update(bytes_read=len(data), exact_length=len(data)==end-start+1,
                                zip_local_header=data.startswith(bytes([80,75,3,4])),
                                zip_end_marker=bytes([80,75,5,6]) in data)
                else:
                    item["bytes_read"] = 0
        except urllib.error.HTTPError as exc:
            item["http"] = exc.code
        except Exception as exc:
            item["error_type"] = type(exc).__name__
        report.append(item)
    return report

def inspect(entry, diagnostics):
    name = entry.get("filename", entry.get("name"))
    desc = entry["content_details"]
    size, checksum = PINS[name]
    if int(entry.get("size", desc.get("size"))) != size or desc.get("sha256_hash") != checksum:
        raise ValueError("publisher pin mismatch")
    url = desc["download_url"]
    if urlparse(url).scheme != "https":
        raise ValueError("expected HTTPS publisher download")
    diagnostic = range_diagnostic(url, size)
    diagnostics[name] = diagnostic
    if not all(x.get('exact_length') for x in diagnostic):
        raise ValueError('publisher range probe rejected')
    stream = RemoteZip(url, size, budget=4*1024*1024-65573)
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
    results, errors, diagnostics = [], [], {}
    for name in PINS:
        try:
            results.append(inspect(by_name[name], diagnostics))
        except Exception as exc:
            errors.append(dict(name=name, error_type=type(exc).__name__, http=getattr(exc, "code", None)))
    report = dict(status="PASS_INVENTORY" if not errors else "BLOCKED_OR_PARTIAL",
                  archives=results, errors=errors, range_diagnostics=diagnostics, raw_waveforms_read=False,
                  physical_identity_verified=False, scientific_acceptance=False)
    text = json.dumps(report, indent=2, sort_keys=True)
    Path("p05_kaist_zip_inventory.json").write_text(text+"\n")
    print(text, flush=True)
    if errors:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
