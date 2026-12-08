# M02 — Branch resolution and research evidence retention
8 December 2026. Reviewed baseline main 9b25cf1d0551179f06269a3ebf72ba7893570355. M01 PR #45 subsequently passed research CI (run 47958434591) and was squash-merged at 2fbdaa26be39ee7f8a5e8b7edaf93c217fa7fe94.

## Decisions
Twenty pre-M01 open PRs were triaged. Two redundant PRs (#28/#29) were closed without merging or deleting their branches; 18 remain open for separate review. M02 is a conservative triage and duplicate cleanup, not blanket acceptance or a complete code audit of every branch.

| PR | Disposition | Reason / next gate |
|---|---|---|
| #5 | Retain, historical engineering evidence | Unique November full-replay/cross-Python reports and demo builder; main lacks docs/RESEARCH_DEMO.md and reports/g5_full_replay_20261112/README.md. Port evidence selectively after verifying provenance; don't replace December dashboard. |
| #7 | Retain draft | Changan/IVST authorized field-source audit; real licensed sample and outcome/reference provenance unresolved. |
| #8 | Retain draft | Xie swap-pack aggregate QA; pilot domain and known NC2023 overlap prevent automatic external EV acceptance. |
| #9 | Retain draft | Cao publisher metadata and DTI independence screen; archive bytes and labels not validated. |
| #10 | Retain draft; candidate for isolated code review | External-cohort fail-closed eligibility preflight; cannot certify independent validation. |
| #11 | Retain draft | TUM Thermal source hash and Bilfinger cross-release lineage; physical identifier crosswalk unresolved. |
| #12 | Retain draft | Four-bus exploratory SOH proxy baseline, negative comparison; RWTH capacity archive access blocked. |
| #13 | Retain draft | 846-EV partial dQ proxy benchmark, separate retrospective task; not frozen-model transfer or measured SOH. |
| #28 | CLOSED, superseded | Explicit UTF-8 reference reads and LF exporters present in main via #43; Charging session risk replaced by immutable reference comparison. Regression coverage retained. |
| #29 | CLOSED, superseded | Main Windows launcher reuses pinned venv, resolves py.exe only if missing; both guard tests present. |
| #30 | Retain draft | Combined Windows fixes partially integrated in #43, but forensic reports and legacy _009 canonical replay evidence remain distinct. Do not merge the old branch wholesale. |
| #31 | Retain draft | Frozen v11/overlap audit and external schema gates; stacked on #30. Reconcile historical readiness wording with #37. |
| #32 | Retain draft; candidate for isolated review | Read-only legacy _009 receipt verifier absent from main; requires original saved output trees and exact provenance. Stacked on #30. |
| #33 | Retain draft | Frozen selection and calibration-role reproducibility; stacked on #31. |
| #34 | Retain draft | Processed-only brand2 candidate; stacked on #33; #36 reports port, but independent closure needs file-level equivalence review. |
| #35 | Retain draft | Brand3 original-source fitting; stacked on #33. |
| #36 | Retain draft | Three-profile development pipeline, stacked on #35. |
| #37 | Retain draft | Actual replay and numerical-boundary abstention, stacked on #36; no model promotion. |
| #38 | Retain draft | Negative v12 pooled-learning experiment, stacked on #37. Preserve result. |
| #39 | Retain draft | v13 transient feature study, stacked on #38; brand2 recall fails, brand3 development gate passes, no independent EVs. |

## Verified duplicate cleanup
PR #28 changed nine files. Read-back of main confirmed explicit UTF-8 in the six original reference-reader call sites, explicit LF in Thermal and Charging monitoring exporters, and replacement of the old Charging session-risk writer by verify_recomputation in components/charging/scripts/session_risk_reference_gate.py. The replacement reads SHA-pinned reference bytes with UTF-8 and preserves reference immutability; regression tests cover the revised path.

PR #29 changed two files. Main launcher retains the pinned environment guard, py.exe discovery inside the missing-venv block, Python 3.12 checks, dependency installation and original ZIP preflight. Both named regression tests are present in main.

Closure comments were posted to #28 and #29. No source branches were deleted, no scientific statuses changed, no research branch was merged and no original data/model artifacts modified. The Windows source review does not establish a fresh Windows execution.

## Remaining action
Use a clean current-main base for any future isolated port, require focused and hosted regression checks and preserve exact research provenance. Prioritize #32 for M06 if original _009 files become available, #10/#31 for M04 admission controls, and #5 historical evidence for final reporting. Keep #7–#13 and #33–#39 as evidence rather than accepted physical-EV functions. M03 proceeds on recorded task metrics regardless of these open drafts. No new raw archive or model runs were performed during M02.
