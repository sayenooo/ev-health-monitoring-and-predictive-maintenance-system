# HealthCar BDAPP — evidence dashboard

Open [index.html](index.html) locally in a browser (download the raw HTML from GitHub). No Python, npm, backend, login, or internet connection is required for the dashboard itself. The dashboard is an evidence viewer, not a live model runner or a replacement for the canonical G5/G6 verifier.

- All ten research branches from the December 1 closure ledger are included; filter by component or A/B module.
- Battery v13 is reported as development evidence, not independent validation.
- The optional local file chooser reads a previously generated runtime_report/summary.json inside the browser, without uploading it. The UI validates the declared inventory schema, research-only flags, five source-separated component rows, counts and stream-hash format. It **does not** verify the actual JSONL bytes, prove provenance, or certify the run. No inventory means runtime counts remain unavailable.
- The interface does not fabricate signals, combine distinct physical assets, or report a vehicle-wide failure probability.
- Verification: 44/44 checks passed on exact saved GitHub JavaScript with a simulated DOM, including every component/module filter, focus restoration, malformed reports and stale file-read races. See [G6 dashboard verification](../../docs/BDAPP_G6_DASHBOARD_VERIFICATION_20261201.md). Developer reproduction: `node demo/bdapp/run_checks.mjs` (no npm dependencies). No real browser/device acceptance or saved stream reattestation claimed.

The canonical saved G5 verifier and full acceptance remain separate. See [closure ledger](../../docs/BDAPP_MASTER_PLAN_CLOSURE_20261201.md).

## Evidence explorer update

The dashboard includes ten published baseline comparison pairs and fifteen original sparse saved outputs with separate source clocks, model versions and available/unavailable states. The expanded regression suite passed 57/57 simulated-DOM checks; see [evidence explorer report](../../docs/BDAPP_DASHBOARD_EVIDENCE_EXPLORER_20261201.md). The earlier 44-check report remains a historical checkpoint. No continuous telemetry or new predictions are claimed.

## Warning lifecycle update

The dashboard adds an eight-step explicitly synthetic warning episode demonstration. It preserves original flags and advice, groups source-isolated episodes, suspends on missing data and illustrates a two-consecutive-clear-record closure policy. 77/77 simulated-DOM checks passed; see [warning lifecycle report](../../docs/BDAPP_WARNING_LIFECYCLE_20261201.md). Real sparse archived samples are not interpreted as actual episode histories. This is not an integrated calibrated Python warning policy.
