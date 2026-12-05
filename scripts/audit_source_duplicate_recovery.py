"""Exercise missing input, duplicate observations and recovery on an archive scenario."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

from run_source_scenario import run, digest


def audit(scenario_path, reference_path, output):
    scenario = json.loads(scenario_path.read_text())
    reference = json.loads(reference_path.read_text())
    if reference["status"] != "passed" or reference["do_not_consume"]:
        raise ValueError("Expected a successful reference replay")
    output.mkdir(exist_ok=False)
    for entry in scenario["sources"]:
        for field in ("input", "manifest", "archive"):
            entry[field] = str((scenario_path.parent / entry[field]).resolve())
    last = scenario["sources"][-1]
    if last["adapter"] != "charging":
        raise ValueError("Expected final Charging source")
    missing = copy.deepcopy(scenario)
    missing["sources"][-1]["input"] = str(output / "absent.csv")
    missing_path = output / "missing.json"
    missing_path.write_text(json.dumps(missing))
    try:
        run(missing_path, output / "missing_run")
    except ValueError as exc:
        if "source file is missing: input" not in str(exc):
            raise
    else:
        raise AssertionError("Missing source was accepted")
    assert not (output / "missing_run").exists()

    original = Path(last["input"]).read_bytes()
    rows = original.splitlines(keepends=True)
    modified = b"".join(rows + [rows[-1]])
    duplicate_path = output / "duplicate.csv"
    duplicate_path.write_bytes(modified)
    manifest = json.loads(Path(last["manifest"]).read_text())
    manifest["input_sha256"] = hashlib.sha256(modified).hexdigest()
    manifest_path = output / "duplicate_manifest.json"
    manifest_path.write_text(json.dumps(manifest))
    duplicated = copy.deepcopy(scenario)
    duplicated["sources"][-1].update(input=str(duplicate_path), manifest=str(manifest_path))
    scenario_bad = output / "duplicate_scenario.json"
    scenario_bad.write_text(json.dumps(duplicated))
    failed = run(scenario_bad, output / "failed")
    assert failed["status"] == "failed" and failed["do_not_consume"]
    assert len(failed["sources"]) == len(scenario["sources"]) - 1
    assert not (output / "failed/report.md").exists()
    log = (output / "failed" / (last["id"] + ".log")).read_text()
    assert "Charging records must be an original chronological prefix" in log, log
    clean = output / "clean_scenario.json"
    clean.write_text(json.dumps(scenario))
    recovered = run(clean, output / "recovered")
    assert recovered["status"] == "passed" and not recovered["do_not_consume"]
    reference_streams = {s["id"]: s["streams"] for s in reference["sources"]}
    assert {s["id"]: s["streams"] for s in recovered["sources"]} == reference_streams
    for source in failed["sources"]:
        assert source["streams"] == reference_streams[source["id"]]
    result = {
        "status": "passed",
        "scope": "Prepared original archive scenario and isolated fault copies",
        "scenario_sha256": digest(scenario_path),
        "runner_sha256": digest(Path(__file__).with_name("run_source_scenario.py")),
        "missing_input_rejected_before_output_creation": True,
        "duplicate_input_hash_rebound": True,
        "completed_sources_before_duplicate_rejection": len(failed["sources"]),
        "failure_report_not_published": True,
        "failure_do_not_consume": True,
        "recovery_streams_match": len(recovered["sources"]),
        "prior_source_outputs_preserved": True,
        "full_g6_acceptance": False,
    }
    (output / "audit.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", type=Path)
    parser.add_argument("reference_summary", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.scenario.resolve(), args.reference_summary.resolve(),
                           args.output.resolve()), indent=2))
