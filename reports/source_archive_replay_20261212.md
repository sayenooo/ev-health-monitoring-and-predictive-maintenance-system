# Source archive replay · 12 December 2026

**PASS_SCOPED.** The revision-attested runner completed with exit 0 on a clean [checkout of a6bfdff](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/commit/a6bfdff46a8068a3b021ac9f74a7164204018f49), tree `4da042fd0ad25a972084dd9c6ec69f041052b8e7`. The Linux run used Python 3.12.16, 4 workers, and the pinned integration dependencies (numpy 2.3.5, pandas 2.2.3, scipy 1.17.0, scikit-learn 1.8.0, pyarrow 26.0.0, joblib 1.5.3).

| Check | Result |
| --- | --- |
| Original inputs | All five ZIPs matched the package registry before and after the run. The pre-run CRC check covered 411 ZIP entries. |
| Source streams | 18/18 pinned stream hashes matched; 10,957 results, including 228 unavailable results. |
| NASA SOH | 1,784 archived forecast rows and 7,136 policy rows; both pinned output hashes matched. |
| Charging A/B | 404,488 A and 155,841 B records; combined historical digest matched. |
| SQLite journals | 22/22 histories verified. The receipt retained 80 original review flags and four original notifications. |
| Receipt binding | Final receipt and all three child receipt hashes rechecked. |
| Revision-wrapper timer | 89.83 seconds using the runner's timer, which starts after initial archive validation. |

Final private receipt SHA-256: `ed3e777b46f053e5cafea3d3084996d63010924f381eec48dc8643021a555ea7`. Only aggregate verification is published. Original ZIPs, stream rows and private receipt contents remain outside Git. The replay covers archived engineering reproducibility. Full G5/G6 scientific acceptance and independent physical-EV validation remain open. The Windows `_009` retained runs were outside this execution.

[Reproduction guide](../docs/BDAPP_FINAL_RUN_GUIDE_20261210.md) · [Earlier exact-checkout replay](plan_audit_replay_20261211/README.md)
