# HealthCar BDAPP — RC1 review checklist (2026-12-01)

**Status: research prototype release candidate prepared for review; not full G5/G6 acceptance.**

## Source baseline and CI

- Documentation PR [#40](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/40) (base main), head 51f597d8a16df372a059b41e32fbcbdd9baba0d6.
- Engineering PR [#41](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/41), stacked on PR #40. Before the browser-test increment, head dc13e0b0a78877d53292fd9002fdeb7093d9abc1, 36 commits ahead of its base, 21 changed files, zero behind.
- [Research integrity run 46553249215](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/46553249215) for that exact head: completed success. All three jobs passed: Python 3.11, Python 3.12 and battery checkpoint. Both matrix jobs ran pytest and release audit; Python 3.12 also exported five source-only component kits. CI does not establish full original-source execution or browser acceptance.
- Dashboard HTML Git blob 25ea8bb0eccd575e81ad5f6e508fb498f8f571e6; test module blob 946b4161f58e8669fa3e2fb8107493825e24607b; Python report blob 17c9f33c038f1fe04ea803fe2239e6533e08ad43. Exact-source 91 logic checks rerun successfully during RC review.
- Chromium test and workflow added in commits bb7c322fb1635d1e6cd0eb66a3f4183790cdfbf0 and 51de57dd69d08dca2277b65cae915e4daf6f3f26. Real-browser run result pending at report preparation. Direct GitHub download from the local browser environment was blocked; no real local browser pass is asserted.

## Gates

| Scope | Result | Evidence boundary |
|---|---|---|
| Five domains / ten A/B studies | Executed | Independent scientific capability acceptance remains open. |
| Saved-result demo, 15 original excerpts | PASS scoped | Ten source streams, 11 task types, independent recomputation; not new ML inference. |
| Dashboard logic | 91 PASS | Simulated DOM, not browser rendering. |
| Targeted Python replay/export/recovery | 36 PASS previously | See load/recovery report; earlier measurements are not new runs. |
| Synthetic replay workload | 50,000 records | 2.0912 s observed; 23,910 records/s; no model inference. |
| Fresh-directory recovery | PASS scoped | No automatic resume, power-loss or disk-full guarantee. |
| Hosted research integrity | PASS on pinned pre-browser head | No hosted browser result yet. |
| Chromium desktop/mobile, file picker and keyboard | OPEN | Test and CI workflow added; check actual completed run before declaring PASS. |
| Original G5 persisted output reattestation | OPEN | Original local Windows run trees unavailable. |
| Full source-input-to-model integration | OPEN | Source-only kit export is not full original-archive inference. |
| Field-calibrated warning policy and independent EV science | OPEN | Synthetic lifecycle is presentation-only. |
| Academic report and final presentation | OPEN | Prepare scoped claims using verified evidence. |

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
