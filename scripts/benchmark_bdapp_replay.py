"""Bounded local saved-result benchmark; never model inference."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from statistics import median
import sys
import platform
import os
import json

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from healthcar.research_replay import run
from healthcar.replay_dashboard_report import export_report


def main():
    manifest = ROOT / 'examples/research_replay/scenario.json'
    result = {}
    with TemporaryDirectory() as t:
        p = Path(t)
        for mode in ('plain', 'sparse', 'export'):
            vals = []
            for i in range(21):
                dest = p / f'{mode}_{i}'
                start = perf_counter()
                if mode == 'export':
                    s = export_report(manifest, p / 'sparse_0', dest)
                else:
                    s = run(manifest, dest, warning_mode=None if mode == 'plain' else 'sparse')
                elapsed = (perf_counter() - start) * 1000
                if s['status'] != 'passed':
                    raise RuntimeError('benchmark replay failed')
                if i:
                    vals.append(elapsed)
            result[mode] = dict(median_ms=round(median(vals), 3), min_ms=round(min(vals), 3),
                                max_ms=round(max(vals), 3), repeats=len(vals))
    print(json.dumps(dict(scope='15 saved records, 10 streams, local file IO; no model inference',
                          python=platform.python_version(), os=platform.system(),
                          arch=platform.machine(), cpu_logical=os.cpu_count(), timing=result), indent=2))


if __name__ == '__main__':
    main()
