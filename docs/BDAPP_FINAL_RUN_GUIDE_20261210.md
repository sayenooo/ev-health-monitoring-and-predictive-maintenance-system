# HealthCar final reproduction entry point (10 December 2026)

The new optional runner connects the 9 December pinned combined verifier to the unified durable journal audit. It copies the 18 source JSONL files byte-for-byte into a derived source-scenario directory, verifies the pinned hashes and retains each original adapter receipt. The derived receipt includes the parent workflow digest; it is not a second model run. A top-level success receipt is published only after both archive and journal stages succeed.

## Run

Use the five exact original ZIP filenames and SHA-256 values in [the package registry](../components/research_packages.json). Do not unpack, rename or repackage them. Run from the repository root in the documented compatible Linux environment, with a fresh output directory outside the repository and archives. See [9 December replay](../reports/g5_uninterrupted_pinned_runtime_20261209/README.md) for the actual validated dependency environment.

```bash
python -m pip install -r requirements-integration.txt
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python scripts/run_healthcar_final.py --packages-dir /path/to/original-zips --output-dir /path/to/new-run --workers 4
```

- `workflow/workflows.json`: pinned archive verification (18 streams, NASA, Charging A/B).
- `source_bridge/summary.json`: derived byte-preserving receipt with parent digest.
- `journals/summary.json`: unified audit receipt, suitable for local import into [journal viewer](../demo/bdapp/journal.html).
- `summary.json`: final combined receipt; absent if any stage fails. Use a fresh output directory for rerun; partial diagnostic files may remain.

For defense without archives, open the offline [dashboard](../demo/bdapp/index.html) and [journal viewer](../demo/bdapp/journal.html). The bundled page displays historical results and expected journal design, not a completed new unified run.

## Verification limits

The 96.83-second historical run does not include the new journal stage. The new tests exercise missing/failed receipts, orchestration ordering and stage failure using synthetic/mocked evidence. The [10 December local source-backed audit](../reports/f07_local_original_source_evidence_20261210/README.md) independently reverified all 18 source hashes and 22 durable histories on the original inputs. It did not execute the full committed CLI or bridge and did not rerun the companions together. The later continuous run passed; see the update below. Full G5/G6 and independent physical EV acceptance remain false. No raw archive is uploaded to CI.


## 10 December — continuous F07 execution update

The committed final runner completed in one uninterrupted invocation on all five SHA-verified original archives (exit 0). All 18 source stream hashes, both NASA policy CSV hashes, 560,329 Charging A/B outputs and 22 SQLite histories passed. All 22 rollback checks passed. The archived computational workflow took 105.83 s; approximately 109.93 s from output directory creation to the final receipt, including the bridge and journal audit. [Continuous F07 evidence](../reports/f07_continuous_final_run_20261210/README.md). This supersedes earlier statements that continuous execution or the positive source bridge run remains open; full G5/G6 scientific acceptance and independent EV validation remain open; the subsequent scoped early-interruption and fresh-restart check is documented below. Earlier separate-run evidence is historical.


## 10 December — controlled interruption and recovery

The actual F07 process group was interrupted with SIGKILL during source replay after the first verified stream (exit -9). No final or workflow receipt was published, no non-zombie process in the group remained, and reusing the incomplete directory was rejected (exit 1). A fresh invocation of the unchanged CLI on the original five ZIPs completed in 105.18 seconds (exit 0), with identical source/companion evidence and 22/22 matching per-journal digests. [Recovery evidence](../reports/f07_interruption_recovery_20261210/README.md). PASS_SCOPED for this early-interruption and fresh-restart scenario; not an in-place resume, exhaustive stage-failure test, or power-loss test. Full scientific G5/G6 and independent field EV validation remain false.


## 11 December — latest verified continuous computational replay (P1.2)

[Continuous replay evidence](../reports/p12_continuous_replay_20261211/README.md): PASS_SCOPED on source revision `d7b62c8`; five verified original ZIPs, 18/18 source streams (10,957 records, 228 unavailable, 80 review flags and four original notifications), NASA 1,784 archived forecasts and 7,136 policy rows (two output hashes), Charging A 238 trials and 404,488 records, Charging B 92 posts and 155,841 records (560,329 combined; exact historical digest), and 22 SQLite journals. Computational workflow: 138.59 s, excluding uninstrumented bridge/journal wall-clock duration. The final receipt was emitted in one uninterrupted invocation. Independent numeric exit code and separate revision-bound wrapper execution were not captured. Earlier timing results remain historical, not controlled performance comparisons. Full G5/G6 and independent field validation remain false; no new model training or physical fault claims. The presentation binary has not been updated by this documentation increment.

## Direct audit: current-main revision wrapper executed

[Exact receipt and process exit](../reports/plan_audit_replay_20261211/README.md) records clean published commit `019371a`, actual `run_final_revision_attested.py` execution, parent exit 0, all five pinned archives, 18 streams, NASA/Charging companions and 22 journals. Use the pinned integration dependencies above. For revision attestation, replace `run_healthcar_final.py` in the command with `run_final_revision_attested.py`; arguments are identical and the checkout must be clean. Parent wall time 92.581 s includes preflight; wrapper time 92.209 s excludes initial preflight. No live-latency or scientific-acceptance claim. Earlier runs and the environment dependency-loss failure remain separately documented.
