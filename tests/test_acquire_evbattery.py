import hashlib
import importlib.util
from pathlib import Path
import pytest

spec = importlib.util.spec_from_file_location("evbattery_acquire", Path(__file__).resolve().parents[1] / "scripts" / "acquire_evbattery.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def fake():
    return {"files": [{"name": name, "size": 3,
                       "computed_md5": hashlib.md5(b"abc").hexdigest(),
                       "downloadUrl": "https://ndownloader.figshare.com/files/123"}
                      for name in (*m.NAMES, "battery_dataset3.tar.gz")]}


def test_excludes_known_overlapping_archive():
    assert [f["name"] for f in m.select_files(fake())] == list(m.NAMES)


def test_rejects_missing_and_duplicate_inventory():
    metadata = fake()
    metadata["files"].pop(0)
    with pytest.raises(ValueError):
        m.select_files(metadata)
    metadata = fake()
    metadata["files"].append(metadata["files"][0])
    with pytest.raises(ValueError):
        m.select_files(metadata)


def test_rejects_missing_digest_and_nonpublisher_url():
    metadata = fake()
    del metadata["files"][0]["computed_md5"]
    with pytest.raises(ValueError):
        m.select_files(metadata)
    metadata = fake()
    metadata["files"][0]["downloadUrl"] = "http://example.org/data"
    with pytest.raises(ValueError):
        m.select_files(metadata)


def test_verify_bytes(tmp_path):
    file = tmp_path / "archive.tar.gz"
    file.write_bytes(b"abc")
    expected = m.select_files(fake())[0]
    assert m.verify(file, expected)["sha256"] == hashlib.sha256(b"abc").hexdigest()
    file.write_bytes(b"abd")
    with pytest.raises(ValueError):
        m.verify(file, expected)


def test_real_publisher_download_url_field():
    metadata = fake()
    for item in metadata["files"]:
        item["download_url"] = item.pop("downloadUrl")
    assert len(m.select_files(metadata)) == 2
