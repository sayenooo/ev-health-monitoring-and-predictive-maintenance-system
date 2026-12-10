# F07 Charging A/B — separate original-source rerun, 10 December 2026

The original Charging ZIP SHA-256 was checked by both source-bound verifiers. The local verifier files matched the Git blobs in repository main: Charging A e28d619a02859dd79f1b9620ac36d7b8e27ff84a, Charging B 4b7dc50a3f3313710efbbef686db91d918a70321. Source-only code was obtained from the research CI kit described in the previous local evidence. Environment: Linux, Python 3.13.5, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, four workers and single numerical-library threads.

## Actual execution

| Measurement | Charging A | Charging B |
|---|---:|---:|
| Trials / post IDs | 238 | 92 |
| Input snapshots / reconstructed session history rows | 202244 | 441072 |
| Normalized runtime outputs | 404488 | 155841 |
| Original notifications | 235 | 14785 |
| Maximum prediction difference from retained reference | 0.0 | 0.0 |
| Separate invocation time (seconds) | 28.451701 | 28.535119 |

Charging A matched 401693 available reference outputs and produced 2795 unavailable outputs; no unavailable output was relabeled as healthy. Charging B reconstructed all 441072 history rows and checked 276 single-row versus batch outputs. Neither run refits a model.

After both invocations, every output file was rehashed and compared to its per-trial or per-post receipt. All 330 files matched; each substream aggregate was recomputed and the concatenation in the historical A-then-B sorted order produced **560329 records, 15020 original notifications**, and SHA-256:

`0211a3fe390df350a1ef592b8f5e67e115c8a7cd0bed38d719f6305b9adeca8b`

This exactly matches the 9 December historical digest. See [aggregate receipt](charging_ab_separate_recheck.json).

## Reproduction

From the repository root, with the original ZIP and compatible environment:

```bash
python scripts/verify_pinned_current_runtime.py "/path/to/HealthCar_Charging_Research_Experiments_Package(2).zip" --output-dir /path/to/new-a --workers 4
python scripts/verify_pinned_session_runtime.py "/path/to/HealthCar_Charging_Research_Experiments_Package(2).zip" --output-dir /path/to/new-b --workers 4
```

The A/B executions were separate. Their time sum is not an end-to-end timing, live latency or a controlled speedup. Together with the earlier 18-source and journal checks and the separate NASA rerun, this establishes scoped component-stage reproduction. The actual committed F07 CLI and bridge still require continuous end-to-end execution and recovery verification. No full acceptance flag or model threshold was changed. Charging B predicts a technical session termination code, not validated physical failure.

[Prior original-source journal and v14 evidence](README.md) · [NASA separate receipt](nasa_separate_recheck.json) · [Historical combined replay](../g5_uninterrupted_pinned_runtime_20261209/README.md)
