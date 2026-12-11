# Product engineering acceptance — 12 December 2026

Status: PASS_SCOPED for integrated synthetic telemetry; P3.3 and P3.4 remain PARTIAL.

## Integrated candidate

- Main merge: `c674e6682938f9b60e9e007d472fe13f9281907b` (#308).
- Tested integrated PR head: `da225829633de249ed0e2a831263b088b611e027`, all 10 checks success before squash.
- Product job 150234452610: 144 Python tests and 109 Node tests, zero failures (exact job logs inspected).
- Chromium job 150234452519: reported PRODUCT BROWSER ACCEPTANCE PASS, thirteen routes, three widths. Scope includes actual CSV sender to loopback HTTP, isolated SQLite and cockpit, synthetic data only.
- #305 cloud local logout boundary hardening; #306 five rotation regressions; #307 eight mocked sender cases; #308 two real HTTP tests and extended Chromium external attach. Counts are subsets of the suite and are not added again.
- The tested head includes previous main changes; post-merge CI is separate.

## Deployment boundary

Render service healthcar-telemetry reports LIVE deployment `dep-dcdvvfmq1p3s738qipag`, commit `82449317800f1d984698479f9090dc7750b098bc`, auto-deploy from `feat/f18-healthcar-product`, not main. Read-only inventory checked on 12 December: 15 product blob paths differ between the deployed revision and integrated main. No branch update, redeploy, billing or environment change was performed. Keep the previously verified defense demo stable; this is a candidate, not a fresh public smoke test. The RC4 freeze is unchanged.

## Remaining gates

Dedicated Supabase project provisioning rejected by the free-project limit; no live two-account isolation. No authenticated physical EV or OBD connection, no field validation, no exactly-once delivery guarantee. Model and scientific acceptance flags unchanged. Before a later deployment, review the complete product diff, verify post-merge CI and public smoke, and retain a rollback target. Do not send private telemetry to the public demo.
