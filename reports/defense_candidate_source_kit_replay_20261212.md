# Candidate original-archive replay — 12 December 2026

**PASS_SCOPED.** New local execution of the source-only kit exported by the successful [PR #274 research CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48829029088), checkout `7ca67725aedc028af4ad3b533c4c68b253250992`. Parent process exited 0; all three parent receipt hashes were independently recomputed and matched. This is not a clean Git checkout or a revision-attested wrapper run. Direct GitHub clone was blocked by DNS. No original private archive or individual telemetry has been uploaded.

## Provenance

All six artifact ZIP digests matched the metadata from GitHub Actions; overlapping extracted paths were accepted only if byte-identical. The combined kit contains 109 files. Runtime inventory blob `20742a1500a0a27861a69187fa50fbbe85ed083d`; reversing the six explicit literal-backslash escapes reconstructs original blob `249fce72706437ca9d43c3fa6e5b950f31a2021d`; local AST equality independently confirmed. The runner was invoked without modifying its exported source.

| Artifact ID | SHA-256 |
|---|---|
| 16546942150 | ebc5b529b8dca140c17d0431f33f95fc73060132667fb490cee925a223f007ee |
| 16546902198 | 0aaff4c725e6957aa1b080e4f1f20d778804fa32c1614cecddf161c48e705a2a |
| 16546872275 | 1cda0f512e69bd53191163b0453dbcc4c37db2a16f71000dc98db535f2b0fe74 |
| 16546147990 | 4493af1cad187789ba8cd00bce5dcf5118886ed452363180472c32284c258adc |
| 16545543096 | 9330201eda55eb3ac57cafd196258a22b9ecf9c451409a5a72ff97abf4919b9b |
| 16545508167 | f6684c0ff7922668660c58ffbcce3de88d5d1ee98ff6edff15ec5b6bc91b3d68 |

Original Battery, Motor, Inverter, Thermal and Charging archive hashes matched the pinned registry before and after execution (5/5). Local environment: Python 3.13.5, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, joblib 1.5.3, thrift 0.20.0; PyArrow absent. This source-kit run is not a fresh pinned dependency install.

## Actual results

| Check | Result |
|---|---|
| Source stream digests | 18/18 matched |
| Source records | 10,957 (10,729 available, 228 unavailable) |
| Original source review flags / notifications | 80 / 4 |
| NASA forecasts / policy rows | 1,784 / 7,136 |
| NASA output hashes | 2/2 matched |
| Charging A / B / total | 404,488 / 155,841 / 560,329 |
| Charging combined historical digest | matched |
| Charging companion notifications | 15,020 (separate population) |
| Durable journal audit | 22/22 |
| Parent receipt digests | 3/3 matched |
| Computational workflow | 129.892280241 s |
| Entire parent process wall time | 137.44 s |
| Parent exit | 0 |

Timing is specific to this run, not a controlled speed comparison or live inference latency. The original final summary SHA-256 is `ef0cf493eae9169d146c765a81411f2a889620b0232027c7b055d983155d24b3`.

Original aggregate summary (content reproduced below, original byte digest stated above):
```json
{
  "bridge_sha256": "87f85e99d111bba6985f0161408c03b3c1f4a72972133f5342dcf9d45a9c107f",
  "do_not_consume": false,
  "full_g5_acceptance": false,
  "full_g6_acceptance": false,
  "independent_ev_validation": false,
  "journal_receipt": "journals/summary.json",
  "journal_sha256": "6ced5f3397d0ce1a065d0b1a6f4f5282c0abc1121a05b6e90ff95ee88e0ae0f0",
  "journals": 22,
  "schema_version": "healthcar.final_research_run.v1",
  "source_streams": 18,
  "status": "passed",
  "workflow_sha256": "032eca92ab1658831f0ecd070b00dad714c36ca68e60eafb7e34117012c44331"
}
```

Strict baseline continuity still reports REVIEW_REQUIRED for the deliberate syntax-only source edit. Do not treat this report as byte-identical continuity, a new exact-checkout attestation, scientific model acceptance, independent EV field validation, or full G5/G6 closure. The frozen defense RC3 is unchanged.
