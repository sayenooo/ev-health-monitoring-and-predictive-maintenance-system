# HealthCar BDAPP — RC1 review checklist (2026-12-01)

**Status: research prototype release candidate prepared for review; not full G5/G6 acceptance.**

## Source baseline and CI

- Documentation PR [#40](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/40) (base main), head 51f597d8a16df372a059b41e32fbcbdd9baba0d6.
- Engineering PR [#41](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/41), stacked on PR #40. Before the browser-test increment, head dc13e0b0a78877d53292fd9002fdeb7093d9abc1, 36 commits ahead of its base, 21 changed files, zero behind.
- [Research integrity run 46553249215](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/46553249215) for that exact head: completed success. All three jobs passed: Python 3.11, Python 3.12 and battery checkpoint. Both matrix jobs ran pytest and release audit; Python 3.12 also exported five source-only component kits. CI does not establish full original-source execution or browser acceptance.
- Dashboard HTML Git blob 25ea8bb0eccd575e81ad5f6e508fb498f8f571e6; test module blob 946b4161f58e8669fa3e2fb8107493825e24607b; Python report blob 17c9f33c038f1fe04ea803fe2239e6533e08ad43. Exact-source 91 logic checks rerun successfully during RC review.
- Chromium test and workflow added in commits bb7c322fb1635d1e6cd0eb66a3f4183790cdfbf0 and 51de57dd69d08dca2277b65cae915e4daf6f3f26. Initial browser CI failed during Playwright installation on Ubuntu 26.04 (run 46554320046). Pinning Ubuntu 24.04 resolved this. On exact head `a3991a6b6e8253f196050c34a330df00c9608c6d`, [Chromium CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/46554497713) and [research CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/46554497883) completed successfully. The browser log records five PASS groups, 91 simulated-DOM checks, and screenshot artifact [15442232186](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/46554497713/artifacts/15442232186). Both Python jobs reported 868 passed (3.11: 5 warnings; 3.12: 1159 warnings). The warning counts are not failures but should be reviewed. No real iPhone/Safari acceptance or local visual screenshot inspection is claimed.

## Gates

| Scope | Result | Evidence boundary |
|---|---|---|
| Five domains / ten A/B studies | Executed | Independent scientific capability acceptance remains open. |
| Saved-result demo, 15 original excerpts | PASS scoped | Ten source streams, 11 task types, independent recomputation; not new ML inference. |
| Dashboard logic | 91 PASS | Simulated DOM, not browser rendering. |
| Targeted Python replay/export/recovery | 36 PASS previously | See load/recovery report; earlier measurements are not new runs. |
| Synthetic replay workload | 50,000 records | 2.0912 s observed; 23,910 records/s; no model inference. |
| Fresh-directory recovery | PASS scoped | No automatic resume, power-loss or disk-full guarantee. |
| Hosted research integrity | PASS on a3991a6 | 868 pytest passes on each Python version; five source-only kits exported on 3.12. |
| Chromium desktop/mobile, file picker and keyboard | PASS scoped | Headless Chromium on Ubuntu 24.04: 1440, 390 and 320 px; offline rendering, no page errors, no external requests. Actual phone/Safari and visual review separate. |
| Original G5 persisted output reattestation | OPEN | Original local Windows run trees unavailable. |
| Full source-input-to-model integration | OPEN | Source-only kit export is not full original-archive inference. |
| Field-calibrated warning policy and independent EV science | OPEN | Synthetic lifecycle is presentation-only. |
| Academic report | Draft prepared | [Final research report](BDAPP_FINAL_RESEARCH_REPORT_20261201.md); review against course-specific rubric before submission. |
| Final presentation | OPEN | Prepare slides and rehearse defense. |

## Defense walkthrough (3 minutes, proposed)

0:00–0:25: Explain the problem, five domains, two modules and independent source boundaries.
0:25–1:05: Show component/module filters, baseline comparisons (Thermal +120s and the negative PRONOSTIA result).
1:05–1:40: Explore actual NASA lab SOH and BMW unavailable warmup; distinguish an origin observation from future truth.
1:40–2:10: Show the explicitly synthetic warning lifecycle. Missing data cannot close an episode; no physical failure probability.
2:10–2:40: Show bundled Python report and reproducibility; explain the 50k synthetic saved-result throughput separately.
2:40–3:00: Limitations, next steps, repository and reproducibility.

Do not claim that these heterogeneous sources represent one physical vehicle, that absent warnings prove health, or that the 50k synthetic replay throughput measures ML inference. Do not claim that PRs #40/#41 have merged. A scientific negative result is not hidden.

## Merge strategy

Review #40 first; #41 depends on it. Do not merge stacked research PRs #30/#32/#37–39 solely to make the repository look complete. Require successful CI on actual merge head and browser evidence for the demo; preserve the original archive and model gates. No threshold changes, new data, or physical vehicle acceptance in this increment.

[Dashboard](../demo/bdapp/index.html) · [Dashboard guide](../demo/bdapp/README.md) · [Master Plan closure](BDAPP_MASTER_PLAN_CLOSURE_20261201.md) · [Load and recovery](BDAPP_LOAD_RECOVERY_20261201.md)
