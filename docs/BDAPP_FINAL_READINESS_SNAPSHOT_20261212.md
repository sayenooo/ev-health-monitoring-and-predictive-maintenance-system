# HealthCar — consolidated readiness, 12 December 2026 KST

Reviewed main at `565a5aa061b03883eedd02009d0e2d0822deab88` after #320 merge; the following snapshot is a documentation update, not an execution attestation at its own merge SHA.

## Decision inventory

| Block | Total | Scoped or designated completion | Partial | Other open |
|---|---:|---:|---:|---:|
| P0 scientific | 10 | 1 (decision review only) | 6 | 3 |
| P1 engineering | 5 | 3 | 1 | 1 |
| P2 defense | 7 | 2 | 4 | 1 |
| P3 product | 5 | 1 | 3 | 1 |
| Total | 27 | 7 | 14 | 6 |

Exact counts: PASS_SCOPED 5; DONE_REVIEW 1; DONE_DELIVERY 1; PARTIAL 14; NOT_ACCEPTED 1; WAITING_ACCESS 2; BLOCKED 1; OPEN 2. These are remaining-work ledger dispositions, not percent completion of the six original plans. Ten research studies conducted, not ten scientific acceptances. No new scientific PASS.

## Integrated research increment

| PR | Evidence and limit |
|---|---|
| #310–312 | Prospective battery sample design and source screens; no independent cohort |
| #313 | NASA/CALCE retained receipt reconciliation; original NASA archive/algorithm unresolved |
| #314–315 | Opt-in fit receipt v2 and unified 50-call inventory; 27 group-list checks, not physical identity |
| #316 | Exposed single-motor load confounding; no independent motor |
| #317 | CORA metric aggregation sensitivity; persistence retains primary MAE advantage |
| #318 | Three exposed thermal reference crossings, lead-time/false-alert tradeoff; no OEM threshold |
| #319 | Autosun prefix alert burden; both pooled numerical goals fail |
| #320 | Beijing metadata screen and Jiaxing same-release comparison; no independent network |

All eleven PRs merged. #320 integrated-head jobs 150255878026 (Python 3.12, 1394 passed) and 150255877974 (Python 3.11, 1394 passed), 7/7 checks before merge. Same suite, not additive. This is not post-merge CI or a new full archive replay. [Current decision ledger](BDAPP_P0_P3_STATUS_20261211.md).

## Submission freeze and demonstration

Read-only nontruncated recursive Git trees reviewed for the exact RC4 revision and main. All eight [RC4 indexed materials](BDAPP_RC4_SUBMISSION_INDEX_20261212.md) match pinned blobs; six also match main, while the research report and research addendum differ. Use the frozen linked artifacts for a consistent defense. Do not replace the PPTX or modify RC4. Latest exact archive replay 89.83 s at a6bfdff (wrapper timing excludes initial archive validation); slide 164.24 s belongs to 8fb6d4a. No comparison of timings as speed gains. Original Windows _009 unavailable. The previously verified public demo is on a separate deployment branch; no new public smoke or rollout in this review. Synthetic telemetry and mocked cloud tests are engineering scope only.

## Before the 17 December defense

1. Student rehearsal with the frozen 10-slide, 600-second script; record actual timing and revise only in a separately versioned candidate if necessary.
2. Obtain actual midterm questions and verify individual contributions with team/student evidence. Do not invent either.
3. Confirm instructor submission format and review the report; prepare offline presentation and demo fallback. Recheck public demo shortly before use without private data.
4. Preserve exact primary metrics and negative baseline decisions; present limitations separately, not as achieved field results.
5. Independent data access, OEM guidance, actual receipt clocks, original Windows evidence and dedicated Supabase project/live RLS tests remain external dependencies. No further tuning of exposed data to force acceptance. No production or full G5/G6 acceptance.

No release creation, raw data acquisition, deployment, outreach dispatch, or new model training occurred in this documentation increment.
