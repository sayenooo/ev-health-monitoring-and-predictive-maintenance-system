# P0.1 private owner-side feasibility census — 12 December 2026 KST

Complements [owner attestation](P01_DATA_OWNER_ATTESTATION_TEMPLATE.md), [F12 admission](BDAPP_F12_EXTERNAL_VALIDATION_PROTOCOL_20261210.md) and [F14 evaluation](BDAPP_F14_EXTERNAL_SCORE_EVALUATION_20261210.md); does not replace any. Intended for an authorized custodian who cannot transfer telemetry. No records requested from or sent to a custodian by this PR. The public EVBattery/Zhang sources remain exposed; no new compatible cohort identified.

Before using, the owner and independent reviewer must agree on exact fault target, horizon, one decision per physical EV, negative follow-up definition, original input semantics, and permissions. The program checks a private owner-prepared per-EV summary JSONL, NOT raw telemetry or independently verified evidence. Dates must include offsets; every external row has role external, stable private ev and pack identifiers (same identity namespace across roles), identity_linked, prior_comparison_complete, input_mapping_verified, permission_reviewed booleans, issue, first_measured, last_measured, last_received, cutoff, outcome (fault/control/unknown), evidence (independent_repair/teardown/reference_test/documented_engineer/alarm_only/unknown), event_earliest, event_latest, followup (null where absent). Exposed rows use same exact field inventory, role exposed; only private identity fields and boolean types are used for those rows. Never include names or VINs in shared receipts. The last_received value must be the maximum receipt time of all included telemetry, not merely a timestamp for the last measurement. The tool cannot check that claim.

Fault candidates require a documented adjudication class and an event interval strictly after issue and within the predeclared complete horizon. Controls require documented evidence and follow-up through horizon. Unknown outcomes, incomplete intervals, noncausal summaries, unresolved overlap comparisons and duplicate external EV/pack identities are blocked. Role intersections use both physical EV and pack keys, including exposed rows before temporal checks. Counts are a conservative illustrative screen, not a redefinition of the original Battery A outcome. The overall historical floor (3 positives, 10 negatives) is necessary only; F14 requires per-profile floors and frozen evaluation. No implicit default horizon, no threshold or model fitting.

```bash
python scripts/audit_battery_owner_feasibility.py --self-test --output /tmp/battery-synthetic.json
python scripts/audit_battery_owner_feasibility.py --input /private/owner-summary.jsonl --horizon-seconds PREAGREED_SECONDS --output /private/aggregate.json
```

Keep all files local to the custodian. Output only counts and fixed flags; do not automatically upload even aggregate small cells, which can be identifying. The independent reviewer must verify permissions, source identities, coverage, clock semantics, outcome and channel mappings and approve any disclosure. A synthetic PASS is not an owner run or admission. P0.1 PARTIAL, P0.2 NOT_ACCEPTED. 

## Executed guard run and inventory integrity correction

[Run 48818471487](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48818471487), job 150100516610, ten synthetic checks passed; research CI 48818471378 passed and #256 merged. [Retained synthetic receipt](../reports/p01_battery_owner_feasibility_synthetic_20261212.json). This is NOT an owner execution. Follow-up: quarantine all otherwise-ready rows when any row is invalid or any explicitly listed exposed identity is unconfirmed; incomplete identity inventory can conceal overlap. Four additional guards registered, not yet confirmed. The historical sample floor cannot pass with an unresolved inventory.

## Custodian handoff (no real data transfer)

1. Owner reviews source terms and the unfilled attestation; agrees with independent reviewer on target, horizon, physical identity namespace and control criteria. Do not send VINs or hashes of private identifiers. If identity mapping cannot be verified, stop.
2. Custodian runs the local census, checks all blocker counts, reconciles the inventory against source records, and retains the private summary. No automatic admission, no upload of small counts; reviewer must authorize aggregate disclosure.
3. Use F12 for independently reviewed eligibility and freeze all model/feature/calibration/threshold artifacts before opening evaluation outcomes. Existing F14 accepts only previously issued scores and adjudicated outcomes. No owner run or eligible frozen external scoring demonstrated. Any numerical result is distinct from independent acceptance.

## Follow-up guard result

[Run 48819036136](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48819036136), job 150102512392: 14 synthetic checks PASS, real_owner_data_read false, scientific_acceptance false. Research CI 48819036212 PASS; #258 merged at ea0dc9a. [Receipt](../reports/p01_battery_owner_inventory_integrity_20261212.json). No real owner evaluation or independent admission.
