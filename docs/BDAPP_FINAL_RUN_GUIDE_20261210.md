# HealthCar final reproduction entry point (10 December 2026)

The new optional runner connects the 9 December pinned combined verifier to the unified durable journal audit. It copies the 18 source JSONL files byte-for-byte into a derived source-scenario directory, verifies the pinned hashes and retains each original adapter receipt. The derived receipt includes the parent workflow digest; it is not a second model run. A top-level success receipt is published only after both archive and journal stages succeed.

## Run

Use the five exact original ZIP filenames and SHA-256 values in [the package registry](../components/research_packages.json). Do not unpack, rename or repackage them. Run from the repository root in the documented compatible Linux environment, with a fresh output directory outside the repository and archives. See [9 December replay](../reports/g5_uninterrupted_pinned_runtime_20261209/README.md) for the actual validated dependency environment.

```bash
python -m pip install -r requirements.txt
python scripts/run_healthcar_final.py --packages-dir /path/to/original-zips --output-dir /path/to/new-run --workers 4
```

- `workflow/workflows.json`: pinned archive verification (18 streams, NASA, Charging A/B).
- `source_bridge/summary.json`: derived byte-preserving receipt with parent digest.
- `journals/summary.json`: unified audit receipt, suitable for local import into [journal viewer](../demo/bdapp/journal.html).
- `summary.json`: final combined receipt; absent if any stage fails. Use a fresh output directory for rerun; partial diagnostic files may remain.

For defense without archives, open the offline [dashboard](../demo/bdapp/index.html) and [journal viewer](../demo/bdapp/journal.html). The bundled page displays historical results and expected journal design, not a completed new unified run.

## Verification limits

The 96.83-second historical run does not include the new journal stage. The new tests exercise missing/failed receipts, orchestration ordering and stage failure using synthetic/mocked evidence. The [10 December local source-backed audit](../reports/f07_local_original_source_evidence_20261210/README.md) independently reverified all 18 source hashes and 22 durable histories on the original inputs. It did not execute the full committed CLI or bridge and did not rerun the companions together. The later continuous run passed; see the update below. Full G5/G6 and independent physical EV acceptance remain false. No raw archive is uploaded to CI.


## 10 December — continuous F07 execution update

The committed final runner completed in one uninterrupted invocation on all five SHA-verified original archives (exit 0). All 18 source stream hashes, both NASA policy CSV hashes, 560,329 Charging A/B outputs and 22 SQLite histories passed. All 22 rollback checks passed. The archived computational workflow took 105.83 s; approximately 109.93 s from output directory creation to the final receipt, including the bridge and journal audit. [Continuous F07 evidence](../reports/f07_continuous_final_run_20261210/README.md). This supersedes earlier statements that continuous execution or the positive source bridge run remains open; full G5/G6 scientific acceptance, independent EV validation and whole-runner injected interruption/recovery remain open. Earlier separate-run evidence is historical.
