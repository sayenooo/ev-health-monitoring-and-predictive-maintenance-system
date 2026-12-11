# Direct six-plan audit and current-main verification, 11 December 2026

## Latest exact main revision

PASS_SCOPED on clean published main commit `019371a20334cf7002538e512636087ae7b00da8` (tree `2c2fe22406c087e2917905f39a6a123df6d209c2`). The parent process recorded **exit 0** in [process.json](current_main/process.json). All five original archive hashes were checked before and after; revision and clean-checkout checks passed. The later PR changes only documentation, CSV tracking and retained receipts, not executable code.

| Check | Result |
|---|---|
| Source adapters | 18/18 hashes; 10,957 records, 228 unavailable, 80 reviews, 4 notifications |
| NASA | 1,784 frozen forecasts; 7,136 policy rows; 2/2 output hashes |
| Charging | 238 trials / 404,488 A records; 92 posts / 155,841 B records; 560,329 combined, historical digest matched |
| Journal audit | 22 source-backed histories, original counts and rollback checks |
| Computational workflow | 87.067 s |
| Wrapper timer | 92.209 s, excludes initial preflight |
| Parent wall timer | 92.581 s, includes preflight and process completion |
| Root pytest at this main revision | 1,271 passed, 6 warnings, 27.36 s |
| Product Python | 97 passed, 32 skipped (129 discovered); product tree unchanged between local tested d6f9e4f and this main revision |
| Product JavaScript | 101 passed, zero failures; same unchanged product tree |
| Battery checkpoint | verify_oct29.py: 18/18 checks, not the entire separate Battery CI job |

[Current attestation](current_main/revision_attestation.json), [workflow](current_main/workflows.json), [bridge](current_main/bridge.json), [journal audit](current_main/journals.json), [final summary](current_main/final_summary.json), [pytest log](current_main/pytest.txt), [product Python](product_python.txt), [product JS](product_node.txt), [Battery checkpoint](battery_checkpoint.txt).

The six root-test warnings are retained by pytest's summary; warning details were suppressed by the execution command. Test counts from repeated runs are not added together. Skipped private-model product cases are not acceptance. No new browser/live deployment verification here.

## Run history and recovery

The first completed local run below was recovered with its exact receipts; its tree `037b5b56b2354f78e10a7321f3ab2be08957cc20` equals published `5b74a0b1a3b7d0a8ca9248a25b328c116443fb70`, merged via PR #192. A separate completed [published-code attestation](published_code_attestation.json) records the same published tree, 121.455 s wrapper time; its parent exit was not independently retained across environment restart, so no parent-exit claim is made for that attempt.

A later [dependency-loss attempt](dependency_failure.md) failed after restart (exit 1, no final receipt): pyarrow/thrift were absent. Full `requirements-integration.txt` was reinstalled, and the latest current-main run above used a fresh output path. Failures and earlier success are not combined into one run.

Reproduce the latest run from the exact published main commit above in a clean checkout:

```bash
python -m pip install -r requirements-integration.txt
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python scripts/run_final_revision_attested.py --packages-dir /path/to/originals --output-dir /path/to/fresh-output --workers 4
python -m pytest -q
```

No raw archives, weights or source telemetry are published. The replay does not train a prefix model or supply new independent field validation. Frozen metrics, baseline decisions and all global acceptance flags remain unchanged. Timing is not a live latency measurement or a controlled benchmark.

---

## Earlier recovered local execution (historical)

PASS_SCOPED on clean commit `30ae0bc2707df3c5585aa3e0cc5f3a27d0b91078` (tree `037b5b56b2354f78e10a7321f3ab2be08957cc20`).
The actual `run_final_revision_attested.py` process completed with independently captured exit code **0**.
All five original archive digests matched before and after the run, and Git revision/cleanliness checks passed.
This is a new uninterrupted run, not a copy of the earlier d7b62c8 execution.

| Check | Observed result |
|---|---|
| Source streams | 18/18 SHA-256 matches, 10,957 results; 228 unavailable, 80 review flags, 4 notifications |
| NASA | 1,784 frozen forecasts, 7,136 policy rows, 2/2 output hashes |
| Charging A | 238 trials, 404,488 records |
| Charging B | 92 posts, 155,841 records |
| Charging combined | 560,329 records; exact pinned digest `0211a3fe390df350a1ef592b8f5e67e115c8a7cd0bed38d719f6305b9adeca8b` |
| Journal audit | 22 source-backed histories; original counts and rollback checks passed |
| Computational workflow | 114.479 seconds |
| Wrapper timer | 119.414 seconds; includes child workflow, bridge/journals, post-run revision/archive checks and dependency capture; excludes initial preflight |
| Root pytest | 1,271 passed, 1 warning, 34.70 s; Python 3.12.16 |
| Focused prefix tests | 28 passed, including 8 new DST regression cases |
| Frozen historical release | iteration19 audit: eight files checked |
| Attached plans | 6/6 exact byte matches to repository PDFs |

The first local final pytest run had one external anyio pytest-plugin deprecation warning. Root pytest does not include the separate Battery checkpoint, product or browser suites. No claims about those suites' current revision are added.

## Retained receipts

[Revision attestation](revision_attestation.json), [workflow](workflows.json), [bridge](bridge.json), [journals](journals.json), [final summary](final_summary.json), [verification inventory](verification.json), [pytest output](pytest.txt).
Receipt bytes are copied unchanged; renamed receipt files retain original SHA-256 values. No raw ZIP, model weights, source telemetry or per-session Charging outputs are published.

## Reproduction

The local tested commit has the same tree as published `5b74a0b1a3b7d0a8ca9248a25b328c116443fb70`. To reproduce a remotely accessible revision, use that published commit, the exact five original ZIPs, Python 3.12 and `requirements-integration.txt`.

```bash
python -m pip install -r requirements-integration.txt
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python scripts/run_final_revision_attested.py --packages-dir /path/to/originals --output-dir /path/to/fresh-output --workers 4
python -m pytest -q
```

The run preserves all frozen metrics. The new Charging prefix utilities are covered by synthetic clock tests; the historical replay exercises the existing session-start runtime, not a newly trained prefix model. Subsequent documentation/CSV edits are not another runtime execution. Timing is not live latency or a controlled performance comparison. Global full G5/G6 and independent EV validation remain false.
