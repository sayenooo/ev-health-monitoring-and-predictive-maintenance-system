# F05 follow-up — durable BMW archive episode sidecar

10 December 2026. Adds an opt-in postprocessing entry point for eight pinned BMW trip streams. Existing archive runner, original streams, thresholds and historical warning playback remain unchanged.

BMW completed 10-second window clocks justify an explicit engineering gap policy of 10 seconds; two consecutive observed clear records close an illustrative review episode. Neither policy is field calibrated. The sidecar checks exact published stream digests and original trip/task identity before processing. All other components remain excluded from this new path until source cadence and session continuity are justified.

SQLite stores canonical inputs and journal outputs atomically. On each batch it reconstructs state and verifies the stored journal. Failed batches roll back; exact latest retries are idempotent. The sidecar compares a split-run recovery with uninterrupted in-memory output, injects a reversed-clock batch, and verifies original flags. It publishes a separate receipt only when all eight trips finish.

Run after the accepted source scenario:
`PYTHONPATH=src python scripts/audit_bmw_episode_journal.py <source-output>/replay <new-episode-output>`

For tests:
`python -m pytest -q tests/test_durable_episode_journal.py tests/test_episode_journal.py`

The new tests use synthetic canonical rows, not original BMW records. The real archive output files are not bundled with the repository. No source-backed execution, actual power-loss test, process-kill recovery or production durability certification is claimed by this commit. SQLite rollback and replay demonstrate bounded engineering behavior, not physical recovery or field warning accuracy. Full G6 acceptance remains false.
