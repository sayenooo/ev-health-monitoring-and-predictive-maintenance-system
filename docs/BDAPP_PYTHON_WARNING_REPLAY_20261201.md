# BDAPP Python warning replay — 2026-12-01

## Implemented

The existing `healthcar.research_replay.run` now has optional `warning_mode` and the CLI exposes `--warning-mode`. The canonical task adapter validates the original event before any warning processing. Each manifest stream has a separate tracker. The standard replay (no warning mode) preserves its existing output format and does not create warning files.

- `sparse`: report original decisions and unavailable reasons per record; no episode ID, open state or duration is inferred.
- `illustrative_contiguous`: group existing review flags, suspend on unavailable records, reset reassessment after repeated review, close after two consecutive available non-review records. This is an explicit demonstration policy for complete ordered inputs; it does not validate input continuity, physical timing or calibrated hysteresis.
- Warning sidecars are written as `.warning.jsonl.partial` and finalized only after all manifest source streams pass validation. The run summary includes counts and SHA-256 of each warning file. A failed summary is never consumable as a complete run. Existing normalized model outputs and source data are not modified.
- Original review, notification, advice, source identity, clock and model version are retained. No notification is dispatched and no physical failure probability is produced.

Developer reproduction from repository root (no user action needed during this development session):

```sh
python scripts/run_research_replay.py --manifest examples/research_replay/scenario.json --output-dir /tmp/healthcar-warning-replay --warning-mode sparse
```

## Verified evidence

Executed in Python 3.13.5 on the isolated development environment. The local source copies were matched to exact Git blob IDs:

| Source | Git blob |
|---|---|
| component_results.py | 0ae290f243bbfda2ddc5bc35abc472305692048d |
| warning_replay.py | b7f58fb725a8eb80ca826b13abd70128c913f87c |
| research_replay.py | 331679a3afba893c3f312a18fe256c9398e8d776 |
| test_warning_replay.py | 6a874d9eecb30b5116c464932d74d98f5275bc0c |
| test_warning_pipeline.py | 0a0f189b6c2c72a963ad8a6797d445fe6dd9c026 |
| original scenario.json | 6f2a6e79b7ed8d92b6e653bffb2b31441532b587 |

**25/25 Python tests passed** (17 tracker tests and 8 pipeline tests), including five-domain synthetic sequences, source isolation, missing inputs, recovery, duplicates/order, malformed flags, model-version changes, late-stream failure, unchanged ordinary outputs and a real archived example test. No hosted CI or repository-wide suite is claimed. Previous 77 dashboard logic tests are a separate historical verification.

The 10 original versioned JSONL excerpts were reconstructed from GitHub contents; all exact SHA-256 hashes matched the existing manifest. The reconstructed manifest also matched its Git blob. Two actual Python sparse replay runs and one ordinary replay completed successfully. The two warning output sets were byte-identical, and normalized outputs matched the ordinary replay byte for byte.

| Archived replay result | Count |
|---|---:|
| Components | 5 |
| Original streams | 10 |
| Task types | 11 |
| Records | 15 |
| Available no-review records | 9 |
| Available review records | 2 |
| Unavailable records | 4 |
| Original notifications | 0 |
| Inferred episodes in sparse mode | 0 |

This is a small real saved-result playback, not new model inference, a full original-archive G5 run, a physical-car test, or scientific acceptance. Positive notification and closure sequences were tested synthetically, not inferred from these sparse examples.

## Next engineering gates

Connect warning sidecars to the dashboard through a verified completed replay report; define source-specific continuity, elapsed duration and closure policy before applying episode grouping to full original streams. Measure actual bounded workload and offline latency, test restart/recovery and real browser rendering. The private two-run G5 outputs, full original-source model execution and independent physical-EV acceptance remain open. No model, source archive, threshold or scientific acceptance flag changed.
