# Final runner stage failure matrix — 11 December 2026

P1 engineering increment. The actual final runner orchestration is exercised with controlled child-stage fixtures, not original archive data. No scientific flags or runtime algorithms changed.

Seven failure cases: archive verification, source bridge, journal audit, invalid journal acceptance, final digest read, interrupted receipt write, and failed atomic receipt publication. For each case: no final success receipt; downstream stages skipped as applicable; failed output cannot be reused or modified by retry; source fixtures unchanged; two clean runs from fresh destinations have identical receipts and independently verified child hashes. Four additional checks reject invalid worker counts before output creation.

Existing F07 actual-source evidence includes early SIGKILL and fresh restart, and existing older orchestration tests exercise child process exit/timeout. This increment complements that evidence; it is not an actual-source failure test at every internal adapter, in-place resume, disk/power-loss proof or full G5/G6 acceptance.

Reproduce: `python -m pytest -q tests/test_final_stage_failure_matrix.py`. [Hosted CI 48719014762](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48719014762) succeeded on Python 3.11 and 3.12, plus the Battery checkpoint. Both root suites include the new 11 controlled tests. This does not attest new archive execution.
