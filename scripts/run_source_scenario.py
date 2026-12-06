"""Run declared source inputs through the existing frozen-model adapters."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ADAPTERS = {
    "battery_electrical": ("run_bmw_new_input.py", "--original-battery-zip"),
    "battery": ("run_bmw_new_input.py", "--original-battery-zip"),
    "motor": ("run_motor_new_input.py", "--original-motor-zip"),
    "motor_persistence": ("run_pronostia_new_input.py", "--original-motor-zip"),
    "motor_prediction": ("run_pronostia_new_input.py", "--original-motor-zip"),
    "inverter": ("run_inverter_new_input.py", "--original-inverter-zip"),
    "thermal": ("run_thermal_new_input.py", "--original-thermal-zip"),
    "charging": ("run_charging_current_new_input.py", "--original-charging-zip"),
}


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1048576), b""):
            value.update(chunk)
    return value.hexdigest()


def run(manifest, output, timeout=1800):
    manifest, output = Path(manifest).resolve(), Path(output).resolve()
    if type(timeout) is not int or not 0 < timeout <= 1800:
        raise ValueError("timeout must be between 1 and 1800 seconds")
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if data.get("schema_version") != "healthcar.source_scenario.v1":
        raise ValueError("unsupported source scenario")
    entries = data.get("sources")
    if not isinstance(entries, list) or not entries:
        raise ValueError("sources must be a nonempty list")
    prepared, ids = [], set()
    for entry in entries:
        identifier, adapter = entry.get("id"), entry.get("adapter")
        if (not isinstance(identifier, str)
                or re.fullmatch(r"[A-Za-z0-9_-]{1,64}", identifier) is None
                or identifier in ids or adapter not in ADAPTERS):
            raise ValueError("invalid/duplicate source ID or unsupported adapter")
        ids.add(identifier)
        paths = {}
        for key in ("manifest", "input", "archive"):
            value = entry.get(key)
            if not isinstance(value, str) or not value:
                raise ValueError("each source requires manifest, input and archive")
            path = (manifest.parent / value).resolve()
            if not path.is_file():
                raise ValueError("source file is missing: " + key)
            if path == output or output in path.parents:
                raise ValueError("output must be outside the input paths")
            paths[key] = path
        prepared.append((identifier, adapter, paths))
    # Exclusive allocation prevents concurrent runs from sharing state.
    output.mkdir(parents=False, exist_ok=False)
    summary = {
        "schema_version": "healthcar.source_scenario_result.v1",
        "status": "failed", "do_not_consume": True,
        "scenario_sha256": digest(manifest), "sources": [],
        "g5_full_acceptance": False, "independent_ev_validation": False,
        "unsupported_paths": ["battery_lab_soh", "nc2023", "charging_session_risk"],
    }
    try:
        for identifier, adapter, paths in prepared:
            script, archive_flag = ADAPTERS[adapter]
            target = output / identifier
            provenance = {key: digest(path) for key, path in paths.items()}
            command = [sys.executable, str(ROOT / "scripts" / script),
                       "--manifest", str(paths["manifest"]),
                       "--input", str(paths["input"]),
                       archive_flag, str(paths["archive"]),
                       "--output-dir", str(target)]
            if adapter == "battery_electrical":
                command.extend(["--electrical-baseline", "--verify-original-raw-windows"])
            if adapter == "motor_persistence":
                command.append("--persistence")
            with (output / (identifier + ".log")).open("wb") as log:
                result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT,
                                        timeout=timeout, check=False)
            if result.returncode != 0:
                raise ValueError("source adapter failed: " + identifier + "; see " + identifier + ".log")
            receipt = json.loads((target / "summary.json").read_text(encoding="utf-8"))
            if receipt.get("status") != "passed":
                raise ValueError("source adapter did not complete: " + identifier)
            if provenance != {key: digest(path) for key, path in paths.items()}:
                raise ValueError("source files changed during execution")
            streams = sorted(target.glob("*.jsonl"))
            if not streams:
                raise ValueError("source produced no result stream")
            summary["sources"].append({
                "id": identifier, "adapter": adapter, "input_sha256": provenance,
                "adapter_code_sha256": digest(ROOT / "scripts" / script),
                "receipt_sha256": digest(target / "summary.json"),
                "streams": {p.name: digest(p) for p in streams},
                "receipt": receipt,
            })
        lines = ["# Source scenario report", "",
                 "Each source retains its own physical identity and clock.", ""]
        for source in summary["sources"]:
            lines.extend(["## " + source["id"], "",
                          "Adapter: " + source["adapter"], "",
                          "Receipt: " + source["id"] + "/summary.json", ""])
        (output / "report.md").write_text("\n".join(lines), encoding="utf-8")
        summary.update(status="passed", do_not_consume=False)
    except Exception as exc:
        summary["error_type"] = type(exc).__name__
        summary["error"] = str(exc)
    partial = output / "summary.json.partial"
    partial.write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n",
                       encoding="utf-8")
    partial.rename(output / "summary.json")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()
    result = run(args.manifest, args.output_dir, args.timeout)
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
