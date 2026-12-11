"""Package selected public defense files with revision and SHA-256 receipts."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

RC4 = "255e71f1c5a6f496adb387e33d8495c25c266bb7"
PINNED = (
    "docs/HealthCar_BDAPP_Defense_Final_20261211.pptx",
    "docs/BDAPP_FINAL_RESEARCH_REPORT_20261201.md",
    "docs/BDAPP_DEFENSE_REHEARSAL_SCRIPT_20261211.md",
    "docs/BDAPP_DEFENSE_RESEARCH_ADDENDUM_20261212.md",
    "docs/BDAPP_FINAL_RUN_GUIDE_20261210.md",
    "docs/BDAPP_P01_LI_V3_ROBUST_CALIBRATION_RESULTS_20261212.md",
    "reports/defense_public_recheck_20261212.md",
    "reports/defense_candidate_source_kit_replay_20261212.md",
    "demo/bdapp/index.html",
    "demo/bdapp/journal.html",
    "demo/bdapp/verified_sparse_replay.json",
)
LATER = (
    "docs/BDAPP_DEFENSE_DAY_RUNBOOK_20261212.md",
    "docs/BDAPP_FIVE_COMPONENT_DEFENSE_STATUS_20261212.md",
    "docs/BDAPP_DEFENSE_RESEARCH_ADDENDUM_20261212.md",
    "reports/defense_final_navigation_audit_20261212.md",
)

def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args]).strip()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pinned", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    assert git(args.pinned, "rev-parse", "HEAD").decode() == RC4
    current = git(root, "rev-parse", "HEAD").decode()
    entries = []
    with ZipFile(args.output, "w", compression=ZIP_DEFLATED) as archive:
        for base, revision, prefix, paths in ((args.pinned, RC4, "RC4", PINNED),
                                             (root, current, "later-notes", LATER)):
            for path in paths:
                payload = (base / path).read_bytes()
                blob = git(base, "rev-parse", revision + ":" + path).decode()
                calculated = hashlib.sha1(("blob " + str(len(payload)) + "\0").encode() + payload).hexdigest()
                assert calculated == blob, path
                dest = prefix + "/" + path
                archive.writestr(dest, payload)
                entries.append({"path": dest, "source_revision": revision,
                                "git_blob_sha1": blob, "sha256": hashlib.sha256(payload).hexdigest(),
                                "bytes": len(payload)})
        archive.writestr("START-HERE.txt",
            "HealthCar academic defense kit\n\n"
            "Extract the whole ZIP. Open RC4/docs/HealthCar_BDAPP_Defense_Final_20261211.pptx.\n"
            "Open RC4/demo/bdapp/index.html locally in a browser for the offline evidence viewer.\n"
            "The later-notes folder contains separate updated preparation notes; the RC4 deck is unchanged.\n"
            "Markdown documents may reference online or omitted repository files: this is a selected kit, not a full repository.\n"
            "The journal viewer requires an actual local receipt; none is invented or bundled.\n"
            "No private original archives, credentials or live data are included.\n"
            "Research prototype: independent field and production acceptance remain open.\n")
        archive.writestr("MANIFEST.json", json.dumps({"schema": "healthcar.defense-kit.v1",
            "pinned_revision": RC4, "notes_revision": current, "files": entries,
            "independent_field_validation": False}, indent=2) + "\n")
    with ZipFile(args.output) as archive:
        assert archive.testzip() is None
        assert len(archive.namelist()) == len(entries) + 2
        for e in entries:
            assert hashlib.sha256(archive.read(e["path"])).hexdigest() == e["sha256"]
    print(json.dumps({"status": "PASS_SCOPED", "source_files": len(entries),
          "pinned_revision": RC4, "notes_revision": current,
          "zip_sha256": hashlib.sha256(args.output.read_bytes()).hexdigest(),
          "zip_bytes": args.output.stat().st_size}))

if __name__ == "__main__":
    main()
