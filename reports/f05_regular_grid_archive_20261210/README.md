# F05 follow-up — regular-grid Thermal and Charging sidecars

10 December 2026. The earlier durable BMW sidecar is unchanged. Adds separately hash-pinned Thermal CUP2_00305 and Charging controlled trial cf63023d81cb5eab postprocessing. This is not session-risk Charging B.

Source runners document completed Thermal 10-second snapshots and Charging 100ms grid. The latter gap is 0.100000001 seconds solely to tolerate float representation; both use two consecutive observed clear records for illustrative engineering grouping. The code validates fixed asset/source identity, adapter receipt, pinned stream hash, native grid alignment and equal clocks across all expected tasks/horizons. Six independent SQLite journals (four Thermal and two Charging A) preserve original flags. No threshold or model change; no episode continuity assumed across sessions. Sparse Motor and Inverter remain excluded until documented cadence and session semantics are established.

Run against a retained accepted source scenario output:
`PYTHONPATH=src python scripts/audit_regular_grid_episode_journal.py <source-output>/replay <new-output>`

Synthetic tests cover six streams, rollback/recovery, missing horizon and corrupted input. Actual source archive output is not available in this increment; hosted tests and source-backed acceptance are separate. No full G6 or independent EV acceptance claim.
