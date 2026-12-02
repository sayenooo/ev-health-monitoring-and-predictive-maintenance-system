# BDAPP G5 integration verification, 2 December 2026

G5 remains open. The offline dashboard accepts a bound inventory produced by Python, all five component domains passed the selected runtime and integration regressions, and the original Windows two-run evidence still needs byte-level reattestation.

## Baseline and evidence reviewed

The Cloud workspace had no usable checkout. A fresh GitHub clone confirmed clean `main` at `961acbc732d54cfb9947dc02a1487848296d30c5`, matching the remote. Changes were prepared in a separate worktree based on that SHA. The review followed the [Master Plan v2.0](../plans/00_master_plan.pdf), [G1–G6 closure ledger](BDAPP_MASTER_PLAN_CLOSURE_20261201.md), [RC1 checklist](BDAPP_RELEASE_CANDIDATE_20261201.md), [research report](BDAPP_FINAL_RESEARCH_REPORT_20261201.md), [component result contract](COMPONENT_RESULT_API.md), and [runtime inventory guide](RUNTIME_OUTPUT_INVENTORY.md).

| Review target | Finding and disposition |
| --- | --- |
| [Draft PR #30](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/30), `2710927` | Selected the UTF-8 reader changes across five domains, explicit LF framing in the Thermal and Charging monitoring exporters, and the Windows launcher change that checks the existing pinned Python 3.12 environment before looking for `py.exe`. The version, pinned dependencies, original ZIP hashes, and pytest gates still apply. |
| Charging session-risk changes in PR #30 | The current verifier can rewrite an extracted copy of the SHA-pinned reference before the runtime verifier checks it. The draft proposes comparing against the immutable reference with a narrowly scoped numerical comparison and separately using the binary calendar features from pinned training rows. Keep these changes under review until both stages can be exercised against the original Charging archive. The local targeted source-only review passed 56 tests, including the reference gate and calendar encoding. |
| [Draft PR #32](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/32), `4bdcf2f` | The verifier checks the persisted receipt and both run layouts, then calls the canonical comparator for provenance, stream hashes and record counts. It was run directly from a detached worktree. The 56 receipt and two-run tests passed. These use fixtures and include a substituted comparator for the receipt-gate tests. The draft stack was left separate. |

Hosted checks on the reviewed historical PR heads show failures or cancellations. [PR #30 run](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/43692472410) · [PR #32 run](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/43701313029). The [baseline main run](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/46594310101) succeeded at `961acbc`.

## Runtime inventory compatibility

The browser accepts Python's `healthcar.runtime_output_inventory.v1` schema, including its mode, research scope flags, five distinct component entries, per-stream digest format, and aggregate counts. A successful producer summary can omit `do_not_consume`. A failed summary or a legacy unbound summary is rejected. The dashboard import checks structure and displays counts. Byte-level validation belongs to the Python inventory builder and saved-run verifier.

The acceptance test imported the actual output of the Python producer in headless Chromium. It used the existing 15 saved source events in a synthetic runner wrapper with calculated stream bindings. No private or regenerated source data was used. All counts below are fixture results.

| Domain | Records | Available | Unavailable | Notifications |
| --- | ---: | ---: | ---: | ---: |
| Battery | 3 | 2 | 1 | 0 |
| Motor | 2 | 2 | 0 | 0 |
| Inverter | 3 | 2 | 1 | 0 |
| Thermal | 3 | 2 | 1 | 0 |
| Charging | 4 | 3 | 1 | 0 |

To repeat the browser check from the repo root with pytest and Playwright 1.57.0 (including Chromium) installed, use the existing inventory test helper to generate a fresh summary.

```bash
inventory_dir=$(mktemp -d)
PYTHONPATH=tests python - "$inventory_dir" <<'PYTHON'
from pathlib import Path
import sys
from test_runtime_inventory import (
    build_synthetic_runner, pin_synthetic_original_runtime_files, run,
)

root = Path(sys.argv[1])
work = build_synthetic_runner(root)
pin_synthetic_original_runtime_files(work)
run(work, root / "runtime_report", require_stream_binding=True)
PYTHON
python demo/bdapp/browser_acceptance.py --artifacts "$inventory_dir/screenshots" \
  --runtime-inventory "$inventory_dir/runtime_report/summary.json"
```

## Executed verification

| Check | Result |
| --- | --- |
| Release audit | Passed, 8 frozen evidence files checked |
| Full regression suite | 879 passed on Linux, Python 3.12.14 with pinned scientific dependencies |
| Five component runtime modules and shared integration tests | 461 passed, including the result adapter, runtime inventory, offline scenario, warning pipeline, and replay robustness |
| Dashboard logic | 91 passed on Node 24.22.3 |
| Real offline Chromium 143, Playwright 1.57.0 | Six groups passed, including five component filters, desktop and mobile widths, keyboard focus, upload and recovery, and rejection of the unbound inventory. Zero page errors or external requests. |
| Windows launcher verification | Static regressions passed. Native PowerShell and Windows execution remain untested on this Linux host. |
| Original archive preflight | Python and all listed dependency pins matched. Zero of five original archives were present, so the preflight blocked before inference. |

The component runtime tests exercise inference or runtime behavior with fixtures and test models where specified. The dashboard and inventory consumption checks replay saved results. The full frozen source-to-model workflow was unavailable on this host.

## Original evidence and remaining acceptance

The checkout, branches and PR sources, accessible workspace and attachment directories, GitHub releases, and GitHub Actions artifact listing did not yield the private `HealthCar_g5_two_runs_009` tree or five original packages. PR #30 separately documents an older compact 12-stage receipt audit. The historical 14 November Windows transcript reports 899 passed, 22 skipped, 5 warnings and a two-run match. The exact code provenance and stream bytes for those runs still require the persisted output.

The PR #32 verifier returned exit 1 with `status=failed` and `do_not_consume=true` when pointed at the missing directory. This verifies the missing-input guard. For actual reattestation, use the intact original `two_run_summary.json` plus `original_run_1` and `original_run_2` trees on the owner’s machine or a read-only mount, following the [exact-revision commands in the closure ledger](BDAPP_MASTER_PLAN_CLOSURE_20261201.md#g5-evidence-recovery-first-action). Keep that evidence outside Git.

Remaining work includes running both original-source replays on the proposed integration revision with the five SHA-pinned archives, confirming Windows text-I/O and Charging numerical parity, and recording the per-source missing-input, recovery, warning and offline workload results on the full scenario. The canonical scenario also leaves laboratory Battery SOH in its separate workflow. Full G5 acceptance, full G6 engineering acceptance and independent physical-EV validation remain open.

## Charging correction following the Colab run

The supplied Colab result for `f2076c1` reports five verified ZIP hashes and nine passing stages out of ten attempted. Charging Session Risk passed 36 checks on 155,841 test records. Charging Runtime then stopped at the exact SHA-256 check for `results/session_risk/healthcar_session_risk_results.jsonl`.

The candidate now compares independently recomputed session events with the original SHA-pinned reference before and after comparison. The reference bytes remain intact. Only `estimate` and `fault_probability` allow absolute roundoff up to `1e-12`; the other fields and row counts must match. The archived runtime replay uses the exact calendar phase values from the SHA-verified training rows in both batch and single-session checks. The original ZIP and runtime hash requirements, model artifacts, decision thresholds and two-run byte comparison remain in force.

From the candidate checkout in Colab, use the pinned Python 3.12 environment and put the output in a fresh directory outside both the checkout and the ZIP directory:

```bash
python scripts/run_g5_charging_focused.py \
  --packages-dir /path/to/original-zips \
  --output-dir /path/to/new-charging-check
```

A passing focused check covers both Charging stages and the unchanged reference hash. The full two-replay workflow and historical `_009` reattestation remain separate.
