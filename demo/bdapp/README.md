# HealthCar BDAPP — evidence dashboard

Open [index.html](index.html) locally in a browser (download the raw HTML from GitHub). No Python, npm, backend, login, or internet connection is required for the dashboard itself. The dashboard is an evidence viewer, not a live model runner or a replacement for the canonical G5/G6 verifier.

- All ten research branches from the December 1 closure ledger are included; filter by component or A/B module.
- Battery v13 is reported as development evidence, not independent validation.
- The optional local file chooser reads a previously generated runtime_report/summary.json inside the browser, without uploading it. The UI validates the declared inventory schema, research-only flags, five source-separated component rows, counts and stream-hash format. It **does not** verify the actual JSONL bytes, prove provenance, or certify the run. No inventory means runtime counts remain unavailable.
- The interface does not fabricate signals, combine distinct physical assets, or report a vehicle-wide failure probability.
- Verification during authoring: ten synthetic validator checks (valid, failed, unbound, inflated acceptance, aggregate mismatch, duplicate component, invalid count, invalid hash, missing count, blocked report) passed; ten distinct evidence rows confirmed. No actual browser/device test or real saved inventory reattestation was performed.

The canonical saved G5 verifier and full acceptance remain separate. See [closure ledger](../../docs/BDAPP_MASTER_PLAN_CLOSURE_20261201.md).
