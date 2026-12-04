"""Run the archive source scenario and its two companion G5 research workflows."""
import argparse
import subprocess
import sys
from pathlib import Path

from report_g5_workflows import ROOT


def replay(packages, output):
    packages = packages.resolve()
    output = output.resolve()
    output.mkdir(exist_ok=False)
    steps = [
        ("source", "replay_verified_source_sessions.py",
         ["--packages-dir", packages, "--output-dir", output / "source"]),
        ("nasa_soh", "run_iteration16_online_soh.py",
         ["--out", output / "nasa_soh"]),
        ("charging", "run_g5_charging_focused.py",
         ["--packages-dir", packages, "--output-dir", output / "charging"]),
        ("report", "report_g5_workflows.py",
         ["--source-summary", output / "source/replay/summary.json",
          "--charging-summary", output / "charging/summary.json",
          "--soh-dir", output / "nasa_soh",
          "--output", output / "workflows.json.partial"]),
    ]
    for name, script, arguments in steps:
        command = [sys.executable, str(ROOT / "scripts" / script),
                   *map(str, arguments)]
        with (output / f"{name}.log").open("wb") as log:
            result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT,
                                    check=False)
        if result.returncode:
            raise RuntimeError(f"{name} failed with exit {result.returncode}. "
                               f"See {output / (name + '.log')}")
    final = output / "workflows.json"
    (output / "workflows.json.partial").rename(final)
    return final


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packages-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(replay(args.packages_dir, args.output_dir))
    except (OSError, RuntimeError) as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
