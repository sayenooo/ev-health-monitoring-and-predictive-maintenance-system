import importlib.util
import json
from pathlib import Path
import shutil
import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("disposition", ROOT / "scripts/verify_baseline_disposition.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def test_repository_freeze():
    assert m.verify()["decisions_verified"] == 5


@pytest.mark.parametrize("change", ["evidence", "promotion", "threshold"])
def test_tampering_fails_closed(tmp_path, change):
    d = json.loads((ROOT / m.MANIFEST).read_text())
    for name in [m.MANIFEST, *d["frozen_evidence_sha256"]]:
        dest = tmp_path / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dest)
    if change == "evidence":
        (tmp_path / next(iter(d["frozen_evidence_sha256"]))).write_text("changed")
    elif change == "promotion":
        d["decisions"][0]["complex_model_promotion"] = True
    else:
        d["minimum_relative_gain"] = .01
    (tmp_path / m.MANIFEST).write_text(json.dumps(d))
    with pytest.raises(ValueError):
        m.verify(tmp_path)
