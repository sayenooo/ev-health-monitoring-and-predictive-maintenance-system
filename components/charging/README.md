# Charging research checkpoint

Selected A/B experiments cover two separate source domains.

- A: controlled current-response MAE **0.1083 A** vs **0.1100 A**, **1.54%** improvement, below the 5% gate.
- B: a technical termination code within 30 minutes of session start; Brier **0.08010** vs **0.09096**, **11.94%** improvement on **155,841** future sessions. Warning precision/recall **51.1% / 42.3%**.
- All **92** test stations already occurred in training. Physical EV identities are unavailable. A termination code is not a diagnosed EV/charger defect.

Read the [research report snapshot (RU)](evidence/research_report_ru.md). The [full execution package](https://chatgpt.com/library?file_id=libfile_8ff3b5ae5f1081918290d83cf977cd60&account_id=personal) retains the source data, trained models and large results; it requires access to the project owner's files. Execution/preparation scripts, pinned requirements, protocols and source metadata are now versioned here. Original import hashes are retained; two helpers now create output directories only inside `main()`, making inference imports read-only. See [IMPORT_PROVENANCE.json](IMPORT_PROVENANCE.json).

Next: unseen-station evaluation, confirmed physical EV identities and failure causes. See the [milestone matrix](../../docs/COMPONENT_MILESTONES.md).

## Run the checks

Use the [common offline runner](../../docs/COMPONENT_RUNNER.md) from the repository root. It verifies the five original archive hashes, creates isolated working copies and runs the repository implementations against their frozen artifacts. No model weights or large third-party data files are committed. The existing script entry points remain under `scripts/`; training/fetching is opt-in and is not invoked by the common runner.

The [Charging runtime interfaces](../../docs/CHARGING_RUNTIME.md) now compute shared results from source-bound snapshots and explicitly available completed-session history. See [runtime verification](../../reports/charging_runtime_20261112/README.md). Models, thresholds and research acceptance remain unchanged.

## 11 December 2026 — raw preparation audits

[Charging A receipt](evidence/raw_preparation_A_20261211.json) · [Charging B first receipt](evidence/raw_preparation_B_20261211.json) · [Hosted run 48716156122](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48716156122). A: all three pinned OSF sources, 313 CSVs and 4,061,379 raw rows reproduced; exact historical grid SHA-256, 237,582 snapshots independently verified; 36 core-duplicate files and prior source interpolation caveat retained. B: both pinned Figshare source ZIPs matched; 441,077 raw / 441,072 valid rows, all temporal role counts, 155,841 test rows / 17,854 positive outcomes, strict history-before-start and unique keys reproduced. The first regenerated session feature Parquet SHA-256 differed from the historical digest. The [executed recheck](evidence/raw_preparation_B_recheck_20261211.json) in [run 48716434237](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48716434237) passed both A and B jobs: B reproduced the exact frozen Parquet SHA-256 and independently reconstructed all ten history features over 441,072 valid records. The first mismatch remains archived; its cause is not established. The historical hash and original models remain unchanged. The private comparison utility `scripts/compare_charging_session_features.py` is available for future discrepancies. Neither table is published. No model retraining, field diagnosis or acceptance upgrade.
