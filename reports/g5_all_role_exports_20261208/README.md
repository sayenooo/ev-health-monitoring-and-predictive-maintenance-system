# G5/C5 — full retained-export v2 adapter and warning verification

8 December 2026. PR #64 passed GitHub CI runs 47995206288 and 47995206357 and merged at 7d653c89e811ee4993826c49550fb459a5ee396a.

## Executed scope
Ran the actual canonical v2 adapter and a shared sparse WarningTracker for every row in six retained JSONL exports from five SHA-256-pinned original ZIPs. Checked per-record identity, numeric estimates, observations, intervals, recommendations, original review and notification flags, and absence of inferred episodes or physical failure probability. The exact source kit implementation files and new verifier/test blobs were compared against repository blob hashes. No new model inference, no resampling or promotion. Streaming serialization is hashed without retaining normalized and warning files, avoiding one file per charging transaction source ID; this is not a full saved-replay manifest execution or a new dashboard acceptance.

| Component | Records | Available | Unavailable | Reviews | Notifications |
|---|---:|---:|---:|---:|---:|
| Battery | 2403 | 2395 | 8 | 97 | 6 |
| Motor | 8449 | 8449 | 0 | 371 | 80 |
| Inverter | 1244 | 1196 | 48 | 96 | 16 |
| Thermal | 205393 | 169208 | 36185 | 5538 | 206 |
| Charging A | 402971 | 401693 | 1278 | 2008 | 235 |
| Charging B | 155841 | 155841 | 0 | 14785 | 14785 |
| Total | 776301 | 738782 | 37519 | 22895 | 15328 |

Both passes succeeded. Second pass reversed component traversal order but retained event order within each source export. All six raw, normalized and warning digests, counts and role distributions match. 133 Thermal role collisions are handled by the actual v2 ordering; no true duplicate or reversed clock was accepted. All original notifications and recommendations were retained. Sparse warning processing does not infer episode lifecycles. Counts are source-domain research outputs, not vehicle faults.

Timing: 50.2915 s first pass and 49.5400 s second pass, including ZIP hash checks, decompression, validation, warning handling, JSON serialization and digest computation. Local Linux Python 3.13.5, AMD EPYC 9V74, five visible logical CPUs. This is not model-inference latency or a real-time deadline test. Three synthetic unit tests passed locally (order independence, duplicate rejection, corrupted archive). Repository CI for this increment pending.

## Reproduction

```bash
python scripts/verify_all_role_exports.py "<original ZIP directory>" --output fresh_acceptance.json
python -m pytest -q tests/test_verify_all_role_exports.py
```

The runner imports the pinned archive inventory from audit_archive_contract.py and uses the actual v2 adapter, serialization and warning code. The output is an exclusive-create JSON receipt only after both passes match. See [acceptance.json](acceptance.json). Local CLI and tests were executed, and matching script/test blobs uploaded.

## Remaining
Do not change global acceptance flags. Full v2 retained-output adapter and sparse-warning verification is demonstrated. The previous full Thermal saved replay and independent dashboard verification remain a separate narrower test. Next: actual sensor-to-result pipeline replay, companion workflows, failure recovery and timing for the current revision. No new independent physical-EV evaluation, no full G5/G6 claim.
