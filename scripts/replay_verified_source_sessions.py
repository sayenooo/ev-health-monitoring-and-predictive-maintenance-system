"""Prepare and replay the documented archive-backed research scenario."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from run_source_scenario import ROOT, digest, run
from run_bmw_new_input import BMW

ARCHIVES = {
    "battery": "HealthCar_Battery_Completed_Research_Package(2).zip",
    "motor": "HealthCar_Motor_Research_Experiments_Package(2).zip",
    "inverter": "HealthCar_Inverter_Completed_Research_Package(2).zip",
    "thermal": "HealthCar_Thermal_Research_Package(2).zip",
    "charging": "HealthCar_Charging_Research_Experiments_Package(2).zip",
}
BEARINGS = ("Bearing1_1", "Bearing1_2", "Bearing2_1", "Bearing2_2",
            "Bearing3_1", "Bearing3_2")


def replay(packages, output):
    archives = {component: (packages / name).resolve()
                for component, name in ARCHIVES.items()}
    registry = json.loads((ROOT / "components/research_packages.json").read_text())["packages"]
    for component, archive in archives.items():
        if digest(archive) != registry[component]["sha256"]:
            raise ValueError("Original archive hash mismatch: " + component)
    output = output.resolve()
    output.mkdir(exist_ok=False)
    entries = []
    cases = [(trip, "battery_electrical", "battery", "bmw",
              ["--trip", trip], "completed_windows.csv") for trip in BMW]
    cases.extend((bearing, "motor_persistence", "motor", "pronostia",
                  ["--bearing", bearing], "completed_features.csv") for bearing in BEARINGS)
    cases.extend([
        ("motor", "motor", "motor", "motor", ["--bearing", "K001", "--limit", "20"], "completed_features.csv"),
        ("inverter", "inverter", "inverter", "inverter", ["--device", "Device2", "--session", "Device2  1"], "completed_captures.csv"),
        ("thermal", "thermal", "thermal", "thermal", ["--asset", "CUP2", "--session", "CUP2_00305"], "completed_snapshots.csv"),
        ("charging", "charging", "charging", "charging_current", ["--trial", "cf63023d81cb5eab"], "completed_current_voltage.csv"),
    ])
    for identifier, adapter, component, preparer, options, csv in cases:
        target = output / ("input-" + identifier)
        archive = archives[component]
        with (output / ("prepare-" + identifier + ".log")).open("wb") as log:
            subprocess.run([sys.executable, str(ROOT / "scripts" / f"prepare_{preparer}_verified_input.py"),
                            f"--original-{component}-zip", str(archive),
                            *options, "--output-dir", str(target)],
                           check=True, stdout=log, stderr=subprocess.STDOUT)
        entries.append({"id": identifier, "adapter": adapter, "archive": str(archive),
                        "manifest": str(target / "manifest.json"), "input": str(target / csv)})
    manifest = output / "scenario.json"
    manifest.write_text(json.dumps({"schema_version": "healthcar.source_scenario.v1",
                                    "sources": entries}, indent=2), encoding="utf-8")
    return run(manifest, output / "replay")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packages-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    result = replay(args.packages_dir, args.output_dir)
    print(result["status"])
    raise SystemExit(0 if result["status"] == "passed" else 1)
