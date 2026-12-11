# P1.2 — continuous archive replay, 11 December 2026

**PASS_SCOPED** on tested source revision `d7b62c8f0b242d6188702d83113424fb96a512fb` (source-only CI run 48749807299). GitHub compare to `cb3429bdaa266bbd72d1aca92c86e6bf5dcf71f7` found six added reports only, no executable changes. A foreground attempt timed out after 14/18 streams and published neither workflow nor final receipt. A fresh independent invocation of the original runner in an isolated process group finished all stages and published [the exact final receipt](final_summary.json). No split outputs were reused. Original ZIPs rehashed before/after and matched all five registry digests. The runner terminated and emitted status passed; an independent numeric process exit code was not captured in this invocation.

| Stage | Result | Seconds |
|---|---|---:|
| Source adapters | 18/18 output hashes; 10,957 records, 228 unavailable, 80 reviews, 4 notifications | 43.098941 |
| NASA | 1,784 archived forecasts; 7,136 policy rows; 2/2 output hashes | 0.433991 |
| Charging A | 238 trials; 404,488 records; zero numeric delta | 46.102803 |
| Charging B | 92 posts; 155,841 records; 276 single/batch matches; zero probability delta | 43.445140 |
| Combined workflow | 560,329 Charging records; 15,020 Charging notifications; historical combined digest matched | 138.594026 |
| Bridge + journal audit | 22 journals, original source counts reconciled | not separately instrumented |

Combined runtime SHA-256: `0211a3fe390df350a1ef592b8f5e67e115c8a7cd0bed38d719f6305b9adeca8b`.

Independent rehash of actual local evidence:

| File | SHA-256 |
|---|---|
| summary.json | f67325b58d9283bf3057706425d3a419042b1e6560febea5a29cd8966c928254 |
| workflow/workflows.json | a1106af1c8b43b0db337c84bb05deb5bde247b6581a9ef4553986eb1ceaeab5d |
| source_bridge/summary.json | 24f830d308756e5d715080df6d48ace01dca9e6499548156add3b5fa1d9bed8f |
| journals/summary.json | 94fc4ec4a299bed3159843e179f4f4723abc15b2773b3dcbede5f33ae4309664 |
| workflow/charging_a/acceptance.json | e1f79dea5536e14877a06debb69f143e786ff02484d2eb36bb783cd412fc2089 |
| workflow/charging_b/acceptance.json | 12b038bdbbf4e1082cfca763c9a3aec0f9991203f882626aeb3aefcdeb53c4e4 |
| execution.log | 91dc1a332b0c7054926d13db865b7b4f610e1b14e345a3fa9f9b7a0a2b73e77f |

Local evidence ZIP (CRC PASS), SHA-256 `a78fffed542465590ccfd03be0b36f68b3247a4cbcd5f7e3bdf3cab59cc8d4a1`; the ZIP itself is not committed. No raw data or model binaries committed. P1.2 computational replay is PASS_SCOPED for this tested revision and unchanged executable paths through cb3429b. Not a separate new revision-bound wrapper run, new training, live inference, or independent EV field validation. Full G5/G6 and independent scientific acceptance remain false. A subsequent executable change requires a new replay.
