# F05 — opt-in warning episode journal (10 December 2026)

Base: 34badb4fb22e4c477693223cfd3c38cd856f4d99. Scope: research engineering prototype, not field-calibrated alert policy.

The existing warning_replay.py sparse/illustrative playback is retained byte-for-byte. Historical 18-stream acceptance and original 80 review / 4 notification counts are not replaced by this new journal.

## Implementation
- EpisodeJournal consumes canonical, already validated results for exactly one source/task/asset/target/horizon stream.
- Explicit positive max_gap in native seconds or recorded cycles; no universal default and no conversion between clocks. clear_after defaults to two available non-review records for engineering tests only.
- Open on original review; continue on subsequent review; suspend on unavailable input; reset quiet streak after a gap. Do not close on first clear after a gap. Close only after the configured count of consecutive observed clear records. Review closure is not physical recovery.
- Stable deterministic episode ID, opened/closed source timestamps, input digest, sequence number, original flags and recommendation. No new physical probability or actual notification dispatch.
- Exact latest-event retry returns appended=False; conflicting duplicate, late arrival, stream mismatch and available model-version change reject without advancing state. Role-aware thermal same-timestamp assessment then input-quality order uses the existing ordered_clock contract.
- Deterministic replay_episode_journal reconstructs state from retained ordered canonical inputs; caller must persist inputs and journal atomically. No transactional store, production scheduler, external delivery or restart durability claimed.

## Validation
Added tests for transitions, gap and missing observations, idempotency, mutation isolation, rejection, deterministic recovery, invalid gap and thermal same-time roles. Run:
`python -m pytest -q tests/test_episode_journal.py tests/test_warning_replay.py`
Hosted CI must verify the implementation. No local Python execution or actual archive-backed execution is attested by this initial commit.

## Remaining
Per-source cadence and session continuity must be established before archive integration. Sparse/unknown cadence remains sparse; do not infer continuity from row order. Unknown source clocks cannot enter the journal. Validate with source-backed fault injections, compare full and interrupted/replayed journal outputs, add durable storage and establish scientifically justified false-alarm and lead-time episode metrics with independently dated outcomes. Original models and thresholds unchanged.

F05: PARTIAL — new opt-in engineering implementation and tests proposed; execution and scientific acceptance pending. No change to G6 acceptance flags.
