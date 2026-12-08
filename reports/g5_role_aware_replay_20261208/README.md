# G5/C5 — versioned role-aware replay, 8 December 2026

PR #63 CI 47993398707 passed and merged at 381a8eb86187c16f0bc59e1388956cbd78ef93dc. This increment implements the identified Thermal event-role distinction in the actual saved-result replay, canonical normalization wrapper, warning tracker and dashboard report exporter. v1 manifest/normalized/warning schemas remain the default; v2 manifest explicitly selects the new schema. Source clocks, model estimates, original decisions, recommendations and domain scopes remain unchanged. Only a Thermal assessment followed by an input-quality event at the same timestamp is allowed. Genuine duplicates, reversed pairs and reversed clocks still fail closed. A missing-input event never creates or clears a warning episode by itself; illustrative contiguous grouping suspends an already open episode.

## Executed local acceptance

Source-only kit from CI 47993398707, artifact 16138405399, plus updated files and tests; all five changed Python implementation/test blobs read back from GitHub matched local hashes. Python 3.13.5. Pinned original Thermal ZIP SHA-256 6da89f202900fcab9d2d624ae4fcb34155a7d3c1ea70ad189a22c1a0d254e8b4. Split retained raw JSONL bytes into 1,683 source-identity streams, preserved source order, generated source hashes and v2 manifest. No new sensor inference.

- Full canonical saved replay v2: 205,393 events, 169,208 available, 36,185 unavailable; 5,538 reviews and 206 original notifications. All 133 legacy collisions preserved, across 127 streams.
- Event roles: 51,709 monitoring assessments, 36,185 input-quality events, 117,499 other results.
- Dashboard export independently ran the same replay and verified the complete summary and all normalized and warning output bytes. Counts unchanged.
- Illustrative contiguous playback of the 127 collision streams: 31,040 records; 581 opened, 570 closed, 270 suspended-unavailable transitions. Original 30 notifications preserved. These are illustrative grouping transitions, not calibrated physical fault episodes.
- Legacy v1 replay of a collision-containing stream correctly rejected duplicate time.
- 12 local unit tests passed, covering v1 normalization preservation, ambiguous roles, duplicate/reversed rejection without state mutation, source isolation, suspension, fail-closed behavior, repeated replay and report bytes.

[Acceptance receipt](thermal_v2_acceptance.json) is the local result of the full replay driver. Portable equivalent runner added to the repository; the exact portable wrapper has not yet been re-executed here. Full repository CI pending. No default v1 output format changes, no component model replacement, no new physical EV validation, no new full G5/G6 acceptance. Existing 6 December Linux archive scenario remains separately accepted. New-input inference and broader five-component replay remain next gates; PyArrow was unavailable in previous local runs.

## Reproduction
```bash
python scripts/verify_thermal_role_replay.py "<original Thermal ZIP>" --output-dir fresh_thermal_v2
python -m pytest -q tests/test_event_identity.py
```

Use a fresh output directory. The runner verifies the original archive hash, preserves input bytes per source, runs the canonical v2 replay, recomputes the dashboard, exercises illustrative warning playback and checks legacy rejection.
