# P0.8 — executed conditional-risk baseline

11 December 2026. A separate retrospective benchmark, extending the existing
[landmark protocol](BDAPP_CHARGING_PREFIX_PROTOCOL_20261211.md). It does not close
P0.8 or P0.9. The previously exposed Jiaxing release is not an independent test.

The model estimates training prevalence among completed sessions that lasted
strictly beyond minute 5, 10 or 15. At each landmark, the target is a technical
termination after issuance and by minute 30 from the session start. The fitting
rule and dates were written before this new calculation; no model selection,
alert-threshold tuning or calibration was performed. Prior exposure of this
release prevents calling this a prospective preregistered experiment.

Only records ending before 1 January 2021 enter training (185,848 sessions).
Tests use the original 1 July–31 December 2021 calendar. Final duration is used
only to reconstruct retrospective eligibility and targets, never as a predictor.
The research forecast function accepts a fixed landmark and independently
confirmed activity; unknown activity produces no probability. It accepts no
current-session end time or outcome. It is not connected to the product runtime.

| Landmark | Conditional training risk | Test sessions | Target events | Conditional Brier | Start-prevalence Brier, same rows |
|---|---:|---:|---:|---:|---:|
| 5 min | 3.6659% | 128,698 | 4,350 | 0.032666 | 0.038662 |
| 10 min | 2.6952% | 121,231 | 3,163 | 0.025411 | 0.032669 |
| 15 min | 1.9755% | 112,705 | 2,348 | 0.020400 | 0.028582 |

The fixed session-start training prevalence is 11.1290%. Relative Brier reductions
of 15.51%, 22.22%, 28.62% reflect conditioning on a session still being active.
They are **not ML gains**, are not comparisons with the historical HGB model or
strongest baseline, and do not satisfy the 5% model-replacement gate. All sessions
at a landmark receive the same probability: ROC-AUC is exactly 0.5. Test populations
overlap across landmarks; do not sum their counts as independent sessions.

The source contains completed sessions only. Receipt clocks, prospective activity,
linked current-session telemetry, physical fault causes and independent network
identity are not established. Full report availability was approximated by end
before the training boundary, not verified against actual report arrival. This
limitation precludes live/independent acceptance. No healthy-control claim is made
for competing terminations, including ambiguous other-fault codes.

## Reproduction and preservation

- [Frozen design](../components/charging/landmark_baseline_protocol.json).
- [Executed aggregate receipt](../reports/charging_landmark_baseline_20261211.json)
  includes source, protocol and executed-script SHA-256. ZIP size and CRC checked;
  441,077 original rows, 441,072 positive-duration rows. No raw records published.
- Run `python scripts/evaluate_charging_landmark_baseline.py <Dataset.zip> --output <new-receipt.json>`.
- Five new tests verify isolation from later outcomes, boundary purging, matched
  scoring, unknown-activity abstention, exact landmark/horizon endpoints and invalid
  outcomes. Together with existing prefix feature/target and new baseline-freeze
  tests: 29 passed locally on Python 3.12.

For an actual telemetry-prefix model, obtain samples, receipt clocks, activity
state and independently ascertained outcomes linked to the same physical sessions,
then use the existing frozen prefix protocol. This benchmark supplies a simple
reference, not that missing evidence.
