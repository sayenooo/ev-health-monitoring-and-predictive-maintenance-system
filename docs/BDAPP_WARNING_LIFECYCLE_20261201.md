# BDAPP warning lifecycle — presentation-layer engineering increment (2026-12-01)

**77/77 exact-source simulated-DOM checks passed, including 20 new warning tests.** Dashboard blob: `43590a01d97e0c3b10ffe37e8958d5eea948ed23`. Test blob: `895af278211e05ff32a85f0bbdcbae3e2fafd30e`.

Master Plan §6 requires threshold, duration, hysteresis, episode grouping, repeated warnings, termination, unavailable status and transparent recommendations. The new browser-only warning tracker is a bounded engineering demonstration of grouping existing flags. Original component thresholds, review/notification decisions and recommendation strings are unchanged. It is not a common calibrated fault-detection policy, a replacement for the Python task-aware adapter, or a live inference system.

## Policy

- Scope key: component, physical asset and type, source identity, evidence domain, clock basis, task, target, horizon and units. Different keys never share state.
- A review opens an episode; subsequent reviews continue the same episode. Original notification flag is retained; no new notification is issued by the tracker.
- Missing input suspends an open episode and resets the consecutive-clear counter; unavailable cannot imply healthy.
- Two consecutive available non-review records close the illustrative episode; renewed review resets the count. This is an explicitly chosen presentation-policy parameter, not a validated physical time duration or threshold. It is only for ordered complete demo sequences, not sparse records.
- Duplicate/reversed clock, malformed input and model-version change fail without state mutation. Source-local clock labels are preserved; no timezone inference.
- Original recommendation is returned unchanged. No physical failure probability or diagnosis is added. The upstream result adapter is still required for full task-specific validation.
- State is in-memory only. No persistence, external notification, device connection or recovery across reload is claimed.

## Evidence boundary

The actual 15 archived representative examples contain 11 available results, four unavailable, two review flags, and zero notification flags. Sparse samples are not used to infer an actual warning episode or duration. The interactive eight-step scenario is explicitly synthetic, with an illustrative original notification flag. It cannot establish real false-alarm rate, lead time, physical faults, or model quality.

## New tests

- PASS: Synthetic lifecycle matches eight declared transitions
- PASS: Original notification flags and advice preserved
- PASS: One episode across repeated reviews
- PASS: Review reopens with a fresh episode number after closure
- PASS: Missing input does not close an active episode
- PASS: Missing input resets consecutive clear count
- PASS: A recurring review cancels reassessment
- PASS: Separate asset IDs have independent episodes
- PASS: Separate source IDs and evidence domains are isolated
- PASS: Separate tasks and horizons are isolated
- PASS: Duplicate event fails without changing state
- PASS: Out-of-order event fails without changing state
- PASS: Unavailable alerts and notification without review rejected
- PASS: Nonfinite and malformed estimates rejected
- PASS: Unknown or invalid clocks rejected
- PASS: Local clocks retain fractional precision and reject offset timestamps
- PASS: Model version change fails closed, warmup may omit version
- PASS: Invalid closure policy rejected
- PASS: Real archived examples are not interpreted as a continuous episode
- PASS: Step controls stop after eight and reset safely

Total: 57 previous + 20 new = 77 passed, executed twice including a fresh fetch of the committed source, in an isolated JavaScript runtime using a simulated DOM. Reproduce with `node demo/bdapp/run_checks.mjs`. No actual browser/device test, live event sequence, original full G5 stream reattestation, or new model inference was performed.

## Remaining

Integrate the common policy into the validated Python replay path, test contiguous original streams with positive notifications, define source-specific duration/gap and closure criteria, evaluate recovery and workload/latency, and complete browser acceptance. G5/G6 full acceptance and independent EV validation remain open.
