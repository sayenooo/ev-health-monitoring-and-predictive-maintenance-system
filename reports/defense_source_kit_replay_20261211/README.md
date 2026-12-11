# Defense source-kit replay — 11 December 2026

**PASS_SCOPED; actual uninterrupted final-runner execution, exit 0.** No full G5/G6, independent field, production, instructor, or legacy _009 acceptance.

## Revision and inputs

Source-only kits downloaded from [successful main CI 48790600472](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48790600472), exact workflow head `b4d79ec9be50c1897b9f54928f2a5729f6e44df7`. All six downloaded ZIP SHA-256 digests matched GitHub artifact metadata, and duplicate paths were accepted only when byte-identical. All five original research ZIPs from the owner's private Library matched the existing registry SHA-256 before the run and the runner checked again at completion. No original data or per-event outputs republished.

| Kit | Artifact ID | SHA-256 |
|---|---|---|
| final | 16524896921 | 800af489a09f4ad010cb425e104f1abd6cd428dfed4b358b21ef5dee696eb8a0 |
| BMW | 16524803558 | 0a7430f776698cc4dbc7ebe07c5e61b94ff76d470f07e209e97aafb0d76a47e1 |
| Motor | 16525101767 | f05d3c810cf7c82994ced2f782246a7aa7a6625d8e80715240da90dbe8ea8114 |
| Inverter | 16525028390 | b53649a868cfdfbe8730e471d92a1f37de5cd635fdae9d4539124bcc5f5ffb04 |
| Thermal | 16524983379 | 27d6d3bac3a85de49ed71f3d5ca2c6413fb929dce7367b1246f3618a619e9094 |
| Charging | 16525282981 | 80ed6468541b8d681d955fc3f38934a0623914ebaa4640ba9b06143717b2d8fe |

The [comparison](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/compare/b4d79ec9be50c1897b9f54928f2a5729f6e44df7...e8370a01a6f14c1df6909642a57447d9d774811b) to frozen defense commit `e8370a01a6f14c1df6909642a57447d9d774811b` shows only the historical research catalog Markdown changed. The release branch `release/bdapp-defense-20261211` was created at that commit; [post-merge CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48791804076) succeeded. Branch is a bounded academic candidate, not a GitHub Release/tag.

## Execution

Ran the unmodified exported `scripts/run_healthcar_final.py` with PYTHONPATH=src, OPENBLAS/OMP/MKL/NUMEXPR threads=1 and workers=4 against five private pinned ZIPs in a fresh output directory. Python 3.13.5, numpy 2.3.5, pandas 2.2.3, sklearn 1.8.0, scipy 1.17.0, joblib 1.5.3, thrift 0.20.0, PyArrow absent. Direct git clone was blocked by DNS in the execution environment. This is source-kit provenance, not a fresh Git checkout, not a clean dependency-install attestation, and not the original focused Parquet verifier.

| Check | Result |
|---|---|
| Original archives | 5/5 matched; unchanged |
| Source streams | 18/18 exact |
| Source results | 10,957; 10,729 available, 228 unavailable, 80 review flags, 4 notifications |
| NASA | 1,784 forecasts; 7,136 policy rows; both output hashes matched |
| Charging A/B | 404,488 + 155,841 = 560,329 records; combined historical digest matched |
| Journals | 22/22; 8 Battery, 6 regular grid, 8 sparse; source totals reconciled |
| Final runner | Exit 0; all three parent-receipt hashes independently recalculated and matched |

Computational workflow monotonic time **102.444093268 s** (sources 33.4993 s; NASA 0.2594 s; Charging A 31.4633 s; Charging B 33.7365 s; additional hash verification included). Entire wrapper wall-clock time was not instrumented. Do not compare as live latency or speedup. [Exact final aggregate summary](final_summary.json) SHA-256 `41afee16a145a742ed82485a4d2c85baef5c2253aa79ebad432593a222cfce5e`. The linked workflow, bridge, and journal receipts were verified locally and are not included in the public repository; their digests are retained in the final summary for provenance. No raw private output published.

This run supports the existing offline research scope only. The earlier exact Git-checkout replay at 019371a and historical slide snapshot remain unchanged; the full revision-attested wrapper was not rerun. Independent EV data, recall threshold, and legacy _009 remain open.
