"""Acquire EVBattery v1 archives 1/2 from Figshare, without reading outcomes.

Academic local use only. No archive extraction or pickle deserialization.
A successful receipt establishes file integrity, not independent EV admission.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from urllib.request import urlopen

ARTICLE = "https://api.figshare.com/v2/articles/23301881/versions/1"
NAMES = ("battery_dataset1.tar.gz", "battery_dataset2.tar.gz")
CHUNK = 1024 * 1024


def select_files(metadata):
    files = metadata.get("files")
    if not isinstance(files, list):
        raise ValueError("publisher file inventory missing")
    selected = []
    for name in NAMES:
        hits = [f for f in files if isinstance(f, dict) and f.get("name") == name]
        if len(hits) != 1:
            raise ValueError("expected exactly one " + name)
        f = hits[0]
        size = f.get("size")
        digest = f.get("computed_md5") or f.get("supplied_md5")
        url = f.get("download_url") or f.get("downloadUrl")
        if type(size) is not int or size <= 0 or not isinstance(digest, str) or not re.fullmatch(r"[a-fA-F0-9]{32}", digest):
            raise ValueError("missing publisher integrity metadata: " + name)
        if not isinstance(url, str):
            raise ValueError("missing publisher download URL")
        parts = urlsplit(url)
        if parts.scheme != "https" or parts.hostname not in {"api.figshare.com", "figshare.com", "ndownloader.figshare.com"} or parts.username or parts.password:
            raise ValueError("unexpected publisher URL")
        if f.get("supplied_md5") and f.get("computed_md5") and f["supplied_md5"].lower() != f["computed_md5"].lower():
            raise ValueError("publisher digests disagree: " + name)
        selected.append(dict(name=name, size=size, md5=digest.lower(), url=url))
    return selected


def verify(path, expected):
    md5 = hashlib.md5(usedforsecurity=False)
    sha = hashlib.sha256()
    n = 0
    with path.open("rb") as source:
        while block := source.read(CHUNK):
            n += len(block)
            md5.update(block)
            sha.update(block)
    if n != expected["size"] or md5.hexdigest() != expected["md5"]:
        raise ValueError("publisher size/MD5 mismatch: " + path.name)
    return dict(name=expected["name"], bytes=n, publisher_md5=md5.hexdigest(), sha256=sha.hexdigest())


def acquire(directory, metadata_only=False):
    with urlopen(ARTICLE, timeout=60) as response:
        metadata = json.load(response)
    files = select_files(metadata)
    if metadata_only:
        print(json.dumps({"article_version": ARTICLE, "files": files, "independent_validation": False}, indent=2))
        return
    directory.mkdir(parents=True, exist_ok=True)
    receipt = directory / "evbattery_acquisition_receipt.json"
    if receipt.exists():
        raise ValueError("existing receipt; use a fresh run directory or verify separately")
    results = []
    for f in files:
        path = directory / f["name"]
        if not path.exists():
            part = path.with_name(path.name + ".partial")
            try:
                with part.open("xb") as out:
                    with urlopen(f["url"], timeout=60) as source:
                        n = 0
                        while block := source.read(CHUNK):
                            n += len(block)
                            if n > f["size"]:
                                raise ValueError("download exceeds expected bytes")
                            out.write(block)
                verify(part, f)
                part.rename(path)
            except Exception:
                # Retain incomplete file for diagnosis; never publish a success receipt.
                raise
        results.append(verify(path, f))
    result = {"status": "ARCHIVES_VERIFIED_ONLY", "article_version": ARTICLE,
              "files": results, "excluded_archive": "battery_dataset3.tar.gz",
              "outcomes_read": False, "independent_validation": False}
    with receipt.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--metadata-only", action="store_true")
    args = parser.parse_args()
    acquire(args.output_dir, args.metadata_only)
