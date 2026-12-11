import importlib.util
from pathlib import Path
import hashlib
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("overlap_screen", ROOT / "scripts/screen_evbattery_nc2023_overlap.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def test_fingerprint_excludes_only_voltage_and_clock():
    a = np.arange(1024, dtype=np.float64).reshape(128, 8)
    b = a.copy()
    b[:, [0, 7]] += 100
    assert m.fingerprint(a) == m.fingerprint(b)
    b[0, 2] += 1
    assert m.fingerprint(a) != m.fingerprint(b)

def test_invalid_snippet():
    with pytest.raises(ValueError):
        m.fingerprint(np.zeros((1, 8)))
    a = np.zeros((128, 8))
    a[0, 0] = np.nan
    with pytest.raises(ValueError):
        m.fingerprint(a)

def test_verify(tmp_path):
    p = tmp_path / "example.tar.gz"
    p.write_bytes(b"abc")
    m.verify(p, (3, hashlib.sha256(b"abc").hexdigest()))
    with pytest.raises(ValueError):
        m.verify(p, (3, "0" * 64))

def test_fixture_exact_screen(monkeypatch, tmp_path):
    # Small mock scan covers each source and deduplicates candidate IDs across brands.
    candidate = "battery_dataset2.tar.gz"
    samples = {candidate: [(1, b"a"), (2, b"b")] + [(i, bytes(str(i), "ascii")) for i in range(3, 199)],
               "battery_brand1.tar.gz": [(i, b"a" if i == 0 else b"unknown") for i in range(198)],
               "battery_brand2.tar.gz": [(i, b"a" if i == 0 else b"unknown") for i in range(49)],
               "battery_brand3.tar.gz": [(i, b"b" if i == 0 else b"unknown") for i in range(100)]}
    monkeypatch.setattr(m, "EXPECTED_SOURCE_SNIPPETS", {name: len(samples[name]) for name in m.EXPOSED})
    monkeypatch.setattr(m, "verify", lambda *a: None)
    monkeypatch.setattr(m, "snippets", lambda p: iter(samples[p.name]))
    out = m.screen(tmp_path, tmp_path, candidate)
    assert out["candidate_ids_with_any_exact_reuse"] == 2
    assert out["candidate_ids_without_exact_reuse"] == 196
    assert not out["physical_independence_verified"]
    assert not out["independent_ev_validation"]


def test_flat_and_nested_tar_members():
    import tarfile
    for name in ("123.pkl", "battery_brand1/123.pkl", "battery_brand1/data/123.pkl"):
        assert m.is_snippet_member(tarfile.TarInfo(name))
    for name in ("column.pkl", "battery_brand1/column.pkl", "battery_brand1/label/labels.pkl", "label/label.csv"):
        assert not m.is_snippet_member(tarfile.TarInfo(name))
