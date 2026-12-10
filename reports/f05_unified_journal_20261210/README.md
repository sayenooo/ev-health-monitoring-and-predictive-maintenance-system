# F05 unified durable journal audit

10 December 2026. Opt-in orchestrator for 18 pinned source streams and 22 SQLite histories: eight BMW, four Thermal, two Charging A, seven Motor and one Inverter. Fourteen are illustrative regular-grid episode journals; eight remain sparse. NASA laboratory SOH and Charging B companion workflows are outside scope.

Preflight checks exact inventory and SHA-256 before allocating output. Existing sidecars exercise rollback/replay and latest retry. The orchestrator reopens each database read-only, checks SQLite integrity and canonical output hashes, compares stored original decision fields and reconciles exact canonical input multisets per source. It rechecks source hashes and publishes a final summary only on success. A failed stage can leave partial diagnostic files, never a top-level success receipt; rerun in a fresh directory. Not a distributed atomic commit or live deployment.

Run against the retained accepted source-scenario replay:
`PYTHONPATH=src python scripts/audit_unified_episode_journals.py <source-output>/replay <fresh-journal-output>`

The CLI uses the committed historical reference. Expected historical totals: 10,957 records, 228 unavailable, 80 reviews and four original notifications. These are prior evidence, not a new unified source-backed execution. Synthetic tests use 94 rows and 22 databases, including preflight corruption and late-stage failure followed by a fresh rerun. Hosted CI must verify the new tests. Actual pinned replay trees are still required. No new archive execution, calibrated field policy or full G6 acceptance claimed.
