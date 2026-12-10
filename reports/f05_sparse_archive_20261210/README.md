# F05 follow-up — Motor and Inverter durable sparse history

10 December 2026. Motor A uses individual Paderborn recording members and Motor B uses PRONOSTIA file identities (six bearing streams). Inverter uses pinned Device2 session captures with source epochs, not an established regularly sampled operational warning clock. No cross-member merging or continuous episode closure is asserted.

The new SQLite sparse store preserves canonical inputs, original flags and output of existing WarningTracker sparse mode. It verifies the stored history on each batch, handles the exact latest retry and rejects older duplicate records or invalid per-source clocks. The sidecar validates eight historical source stream hashes, identities, receipts and counts, then checks transaction rollback and deterministic replay. It does not modify accepted source output bytes.

Run on accepted original output:
`PYTHONPATH=src python scripts/audit_sparse_episode_history.py <source-output>/replay <new-output>`

Synthetic tests exercise the eight histories, tamper rejection and corrupted input. Original source archives and actual replay trees are not available for this increment. Sparse storage is not a calibrated warning episode policy. Full G6 and independent physical validation remain open.
