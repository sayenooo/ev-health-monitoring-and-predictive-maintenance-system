"""Re-fetch pinned PHM mirror, re-extract source-scale features and compare frozen preparation evidence."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
import urllib.request
import urllib.error
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "components/inverter"
EXPECTED = {"transients": 694, "cohort_rows": 622, "causal_feature_rows": 574, "future_target_pairs": 526}
INNER_SHA = "77cc930c68d7674e694b4aa4f33b94e854bb66b147deb170d0131662f176c2e0"

def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def inventory(path):
    with zipfile.ZipFile(path) as z:
        return [dict(name=i.filename, size=i.file_size, compressed=i.compress_size, crc=i.CRC)
                for i in z.infolist()]

def check_inventory(path, reference):
    actual = inventory(path)
    expected = json.loads(reference.read_text())
    if len({i["name"] for i in actual}) != len(actual):
        raise ValueError("duplicate ZIP member names")
    if sorted(actual, key=lambda x: x["name"]) != sorted(expected, key=lambda x: x["name"]):
        raise ValueError("ZIP inventory mismatch: " + path.name)
    return len(actual)

def run(output):
    manifest = json.loads((COMPONENT / "sources/archive_manifest.json").read_text())
    frozen = json.loads((COMPONENT / "reference/runtime_sources.json").read_text())
    with tempfile.TemporaryDirectory(prefix="igbt-raw-audit-") as tmp:
        work = Path(tmp)
        for folder in ("scripts", "sources"):
            shutil.copytree(COMPONENT / folder, work / folder)
        def execute(script):
            subprocess.run([sys.executable, str(work / "scripts" / script)], check=True)
        outer = work / "data/raw/NASA_IGBT_Mirror.zip"
        inner = work / "data/raw/IGBTAgingData_04022009.zip"
        inner.parent.mkdir(parents=True, exist_ok=True)
        official = "https://data.nasa.gov/docs/legacy/IGBTAgingData_04022009.zip"
        failures = []
        outer_count = None
        source_url = manifest["source_url"]
        outer_digest = None
        # Try the historical URL and the equivalent percent-encoded S3 key.
        candidates = [source_url, source_url.replace("+", "%20"), official]
        for url in candidates:
            target = inner if url == official else outer
            try:
                with urllib.request.urlopen(url, timeout=90) as src, target.open("wb") as dst:
                    shutil.copyfileobj(src, dst)
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                failures.append({"url": url, "error": str(exc)})
                target.unlink(missing_ok=True)
                continue
            source_url = url
            if target == outer:
                if outer.stat().st_size != manifest["bytes"] or sha(outer) != manifest["sha256"]:
                    raise ValueError("historical outer archive identity mismatch")
                outer_digest = sha(outer)
                outer_count = check_inventory(outer, work / "sources/archive_inventory.json")
                with zipfile.ZipFile(outer) as z:
                    name = next(n for n in z.namelist() if n.endswith("IGBTAgingData_04022009.zip"))
                    with z.open(name) as src, inner.open("wb") as dst:
                        shutil.copyfileobj(src, dst)
            if sha(inner) != INNER_SHA:
                raise ValueError("historical inner archive identity mismatch")
            break
        else:
            receipt = dict(status="SOURCE_ACQUISITION_BLOCKED", failures=failures,
                           archive_identity_matches=False, models_retrained=False,
                           scientific_acceptance=False)
            with output.open("x") as f:
                json.dump(receipt, f, indent=2)
            print(json.dumps(receipt, indent=2), flush=True)
            raise SystemExit(3)
        inner_count = check_inventory(inner, work / "sources/inner_inventory.json")
        execute("audit_inverter_data.py")
        execute("prepare_inverter_tasks.py")
        results = work / "results"
        audit = json.loads((results / "audit_summary.json").read_text())
        prep = json.loads((results / "preparation_summary.json").read_text())
        members = json.loads((results / "source_members.json").read_text())
        observed = {"transients": audit["transients"], **{k: prep[k] for k in EXPECTED if k != "transients"}}
        hashes = {}
        for name in ("results/modeling_cohort.csv", "results/inverter_task_cards.json"):
            digest = sha(work / name)
            hashes[name] = {"actual": digest, "expected": frozen["files_sha256"][name],
                            "byte_match": digest == frozen["files_sha256"][name]}
        cohort = pd.read_csv(results / "modeling_cohort.csv")
        pairs = pd.read_csv(results / "B_future_targets.csv")
        keys = ["device_id", "session_id", "epoch", "capture_index"]
        if cohort.duplicated(keys).any() or pairs.duplicated(keys).any():
            raise ValueError("duplicate cohort or target keys")
        if not pairs.actual_horizon_s.between(48, 72).all():
            raise ValueError("forecast horizon mismatch")
        if not (pairs.target_epoch - pairs.epoch == pairs.actual_horizon_s).all():
            raise ValueError("forecast chronology mismatch")
        sessions = cohort.groupby(["device_id", "session_id"], sort=True).agg(
            records=("epoch", "size"), start_epoch=("epoch", "min")).reset_index()
        expected_sessions = {(x["device_id"], x["session_id"]): x["start_epoch"] for x in frozen["sessions"]}
        actual_sessions = {(x.device_id, x.session_id): x.start_epoch for x in sessions.itertuples()}
        receipt = dict(status="INVERTER_RAW_PREPARATION_AUDIT", source_url=source_url, acquisition_failures=failures,
                       outer_sha256=outer_digest, outer_archive_identity_matches=outer_digest is not None, inner_sha256=sha(inner), outer_inventory_entries=outer_count,
                       inner_inventory_entries=inner_count, archive_identity_matches=True,
                       observed_counts=observed, expected_counts=EXPECTED, counts_match=observed == EXPECTED,
                       audit_summary=audit, preparation_summary=prep, source_members=members,
                       historical_file_hashes=hashes, session_start_epochs_match=actual_sessions == expected_sessions,
                       actual_sessions=sessions.to_dict("records"), horizon_check=True,
                       publisher_byte_identity_independently_verified=False,
                       physical_ev_validation=False, models_retrained=False, scientific_acceptance=False)
        with output.open("x") as f:
            json.dump(receipt, f, indent=2, allow_nan=False)
        print(json.dumps(receipt, indent=2, allow_nan=False), flush=True)
        if observed != EXPECTED or actual_sessions != expected_sessions or not all(x["byte_match"] for x in hashes.values()):
            raise SystemExit(2)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args().output)
