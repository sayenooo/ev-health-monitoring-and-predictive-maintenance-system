# Dual-model workspace integration — 2026-12-11

Actual local Python unittest run: 8 tests passed, 0 skipped, 0.797 s. Both private numeric exports loaded with verified SHA-256 using the existing runtime. Real loopback HTTP requests exercised both model APIs, authorization, invalid-input isolation, homepage, Charging HTML and unknown routes.

Thermal API local blob: 459d895482b6296d57b91599706edc607bdc131a (before the latest HTML-serving change). Charging API local blob: c3d9fcb5b2e0bd38d0a7bc8ce8e6486a70faf79a. Workspace local blob: c79e075184f9e8327c451b2fba86923d099ea9d5. Numeric runtime local blob: 1a0904f0a7e0d32fe262e52b141299e2db34ebe0.

Synthetic input histories and a minimal test segment manifest were used. This is scoped backend integration, not a test of the latest full GitHub revision, Thermal HTML delivery, browser behavior, archived Thermal parity or field performance. No public deployment or model permissions established. No model artifacts published.

Reproduce from product/ with HEALTHCAR_THERMAL_TEST_MODEL and HEALTHCAR_CHARGING_TEST_MODEL set to the private JSON export paths: python -m unittest -v test_workspace_models.
