# 10 December — original-source durable journal verification and Battery v14 receipt

## Scope and provenance

All five original ZIP SHA-256 values matched the registry. GitHub Actions source-only kits from research run 48540703724 (artifacts 16402314100, 16403450713, 16402683857, 16401994338, 16402094284) were extracted in a Linux Python 3.13.5 environment (NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0). The four journal modules' Git blob hashes were independently checked against main 8339794f505f987e08e8a346e6197225b12805b9: episode_journal 0611995c8f11f62ac12be7e090d962d9b884afc9; durable_episode_journal 54ce6e62d252aec8918f31d74571414dfa2c5f15; durable_sparse_journal b82381fb5d3b23f2a4832b00e14f18497d469cbb; warning_replay 2998b177941442f69e5443a14e887f4f2c16942b.

A local harness used the existing source preparation and model adapter commands for the 18 pinned cases. The first invocation was interrupted by the environment timeout after 15 matching streams; the remaining Inverter, Thermal and Charging A streams were run in a separate fresh output directory. All 18 actual JSONL digests matched the historical reference. This was not an uninterrupted combined workflow, nor execution of the committed F07 CLI or its bridge. NASA and full Charging A/B companions were not rerun in this increment.

An independent local harness then used the CI-exported journal modules, grouped the exact source records by the supported policies, checked the equal task/horizon clocks for Thermal and Charging, compared uninterrupted in-memory output to split SQLite replay, injected invalid batches, checked rollback, retried the latest row, reopened SQLite read-only, checked integrity, and compared every stored input/output pair and original decision fields. All 22 journals passed, including rollback for all 22. Local journal-check elapsed time 3.5902 s (not live latency, no new source inference included). Aggregate evidence JSON SHA-256 dc593562ca9f92c6b498164def2dbff88a3f7f9db5f1409d040fe2fc13a2050e. Only aggregate evidence is described here; no third-party source files or SQLite data are committed.

| Component | Records | Unavailable | Review flags | Original notifications | Journals |
|---|---:|---:|---:|---:|---:|
| Battery | 555 | 8 | 20 | 4 | 8 |
| Motor | 7552 | 35 | 1 | 0 | 7 |
| Inverter | 196 | 4 | 7 | 0 | 1 |
| Thermal | 1624 | 170 | 44 | 0 | 4 |
| Charging A | 1030 | 11 | 8 | 0 | 2 |
| Total | 10957 | 228 | 80 | 4 | 22 |

Regular-grid groups opened 50 review episodes and closed 49 under the illustrative policy (Battery 12/11, Thermal 31/31, Charging 7/7). These are research review transitions, not diagnosed failures or physical recoveries. Sparse Motor and Inverter retain eight review observations without inferred episodes. Full G5/G6 acceptance and independent EV validation remain false. A real execution of the committed unified runner and full-stage recovery is still open.

## Battery v14 direct artifact inspection

Downloaded aggregate artifact 16402373862 from CI run 48540703724 and read strict-calibration-v14.json (SHA-256 69ee6c5afceca3d2d9a6a98e1ba00f5aa12137ac1f63433cc7c36e226434e922). Status DEVELOPMENT_ONLY, independent_final_test false, promotion_allowed false, outer_calibration_selection_overlap 0, 15 outer folds, 120 inner fits, 15 final fits. Two original-feature candidates only.

| Profile | EVs | TP | FN | FP | TN | Recall | FPR | ROC-AUC | AP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Brand 1 | 198 | 19 | 11 | 13 | 155 | 63.33% | 7.74% | 0.8353 | 0.6198 |
| Brand 2 | 49 | 10 | 6 | 2 | 31 | 62.50% | 6.06% | 0.7737 | 0.6881 |
| Brand 3 | 100 | 6 | 3 | 8 | 83 | 66.67% | 8.79% | 0.9451 | 0.4992 |

All three fail the prespecified 70% recall gate. No model or thresholds promoted. The artifact's recall interval bounds are 43.86–80.07%, 35.43–84.80%, 29.93–92.51% respectively; these are the artifact's reported intervals, not independent field estimates. All 347 EVs previously exposed. Do not tune on these outcomes to obtain an artificial pass.

## Subsequent separate NASA companion rerun

After this local journal audit, the original Battery ZIP's held-out NASA forecasts were extracted and matched Git blob f81e5cec140a292f8deb8a801433d2066d11f782. The existing evaluate_replay procedure regenerated 7,136 policy rows from 1,784 forecasts, and both CSV SHA-256 values matched the historical pinned digests. [Separate rerun receipt](nasa_separate_recheck.json). This does not refit NASA models, rerun full Charging A/B, or establish continuous F07 execution.

## Subsequent separate Charging A/B reruns

Both original-source verifiers passed on 10 December: Charging A 404488 outputs from 238 trials, Charging B 155841 outputs from 92 post IDs. All 330 output file hashes and the combined historical digest matched. See [actual Charging rerun](CHARGING_AB_RECHECK.md) and [aggregate receipt](charging_ab_separate_recheck.json). This supersedes the earlier open companion-rerun item only at the separate-stage scope. Continuous F07 execution remains open.
