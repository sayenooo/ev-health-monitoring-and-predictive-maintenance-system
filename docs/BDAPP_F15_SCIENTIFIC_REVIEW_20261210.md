# F15 — statistical uncertainty and scientific review

10 December 2026. F14 (#105) passed push CI and merged. F13 outreach requests were sent on 10 December; source approval, receipt, eligibility and independent outcomes have not been established. This increment adds reporting code only.

## Current acceptance matrix

| Scope | Status | Evidence / blocker |
|---|---|---|
| G1–G4 selected research | Completed in research scope | Ten studies, including negative comparisons; not all numeric gates passed. |
| G5/G6 archive scenario | PASS_SCOPED | Original-source F07 execution and scoped restart/rollback; legacy retained-tree reattestation remains separate. |
| Battery A | NOT_ACCEPTED | v14 recall below 70% in all profiles; independent compatible cohort and dated physical-fault labels unavailable. |
| Charging B | NOT_ACCEPTED for independent network | Historical retrospective 19-post holdout, 7.22% Brier skill; not a new network. |
| Full scientific / deployment acceptance | OPEN | Source independence, artifact freeze, inference provenance, labels and independent review missing. |

## Reproduce the statistical report (private local inputs)

Complete F12 source admission and F14 score generation/review protocol first. See [F14](BDAPP_F14_EXTERNAL_SCORE_EVALUATION_20261210.md).

```bash
python scripts/report_external_scientific_review.py \
  --plan /private/frozen_plan.json \
  --predictions /private/issued_predictions.csv \
  --outcomes /private/adjudicated_outcomes.csv \
  --expected-plan-sha256 PRECOMMITTED_PLAN_HASH \
  --expected-predictions-sha256 PRECOMMITTED_PREDICTION_HASH
python -m pytest -q tests/test_external_scientific_review.py
```

The CLI reuses F14's strict input and hash checks, not a mutable summary report. Outputs point metrics and descriptive uncertainty. Exit 0 means a report was produced, not that any gate or scientific acceptance passed. Exit 2 means invalid input.

Battery A: report pointwise 95% Wilson intervals for recall, FPR and precision overall and per predeclared profile. Unit is a physical EV, not a window; independent Bernoulli observations are an assumption requiring external evidence. Unknown outcomes and abstentions are handled by F14. Rate-bound support is withheld for incomplete inputs. AUC/AP intervals and multiplicity-adjusted inference are not implemented. The original point-metric gates remain unchanged; interval support is an additional descriptive diagnostic, not a new acceptance threshold.

Charging B: report a paired percentile bootstrap interval for session-weighted Brier skill (2000 replicates, seed 20261210), resampling complete predeclared station clusters with replacement. Each station contributes its total candidate and baseline squared errors; the ratio uses the same resampled stations for both. Require complete paired evidence, both classes overall, a nonzero baseline and at least 10 station groups; suppress intervals if fewer than 95% of bootstrap replicates are valid. The 10-group floor is a reporting safeguard, not a statistical power guarantee. Verify that groups truly represent independent stations or larger dependence clusters (not merely arbitrary charging posts). Temporal/shared-network dependence and selection bias are not resolved by this bootstrap. No prospective guarantee, AUC/AP confidence interval, or production model promotion is claimed.

All scientific acceptance flags remain false even if point estimates and interval diagnostics look favorable. The code cannot authenticate data rights, group identities, artifact digests, chronological freeze, inference or reviewers. Keep raw data and reports private. No external score, independent field evaluation or actual acceptance has been produced in F15.

## Remaining work

F13: receive and verify source permissions, metadata, identities, compatible inputs and adjudicated outcomes. F14: freeze actual artifacts, establish inference and produce prospective issued scores before opening labels. F15: independent scientific reviewer evaluates provenance, sampling, uncertainty and limitations; retain failed gates. F16: synchronize academic delivery with the exact supported claims. Do not manufacture a positive result to close the plan.
