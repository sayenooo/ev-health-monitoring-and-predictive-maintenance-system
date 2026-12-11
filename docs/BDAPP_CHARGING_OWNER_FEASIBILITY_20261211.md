# Charging B — owner-side feasibility exchange (2026-12-11)

Purpose: a data custodian can run a local census and return approved aggregate results without transferring raw private telemetry. This is a feasibility tool, not a validated model, evidence authentication, formal access authorization, or independent scientific acceptance.

## Requested evidence

Before execution, agree on permissible processing and reporting, original source/version and collection dates, physical post/vehicle/network identity mapping, clock synchronization and actual receipt semantics, activity semantics, terminal-code adjudication, completeness watermark, sampling/selection and omitted records. Document how IDs are stable across roles. Never use unrelated datasets joined by row order. Never infer SOC or terminal reasons from power or final readings.

## Local input contract

One UTF-8 JSON object per line per session. Use explicit offset-aware ISO-8601 times, globally consistent anonymous physical IDs, network-local session IDs, and predeclared role (development / calibration / external). Role assignment must be fixed before examining outcomes. Private file stays on the custodian's system; do not upload it to GitHub or Actions.

- role, network, physical_post, physical_vehicle, session_id, start, evaluation_cutoff, complete_through (nullable actual event-ascertainment watermark).
- readings: array of session_id, measured_at, received_at, current_a, voltage_v, power_kw, soc_pct. Finite numeric values; actual receipt timestamp, no invented delay. Duplicate known measurement clocks rejected under the existing canonical feature contract.
- activity: dictionary keyed "5", "10", "15"; each has independently linked active boolean, measured_at, received_at. Must be available at issuance; this wrapper conservatively requires freshness <=120 s. Owner must attest activity semantics and linkage.
- completion: null or session_id, start, end, reported_at, and the six mutually exclusive canonical termination flags is_full_charge, is_user_stop, is_nonsystem_fault, is_system_issue, is_EV_fault, is_other_fault. Mapping must be adjudicated from source codes, not guessed. Ambiguous codes remain unknown.

Canonical feature and target implementations are unchanged: 5/10/15 min, horizon fixed at start+30 min, four signals, minimum three observations, max 120s gaps/age, actual report cutoff and completeness. The earlier OCPP parser checks only current/voltage/power and does NOT satisfy the full canonical feature contract; source adapters must additionally establish actual SOC.

## Reproduction

From an approved pinned repository checkout, run the synthetic smoke first:

    python scripts/audit_charging_owner_feasibility.py --self-test --output synthetic.json

Then, solely in the owner's approved local environment:

    python scripts/audit_charging_owner_feasibility.py --input /private/normalized_sessions.jsonl --output aggregate.json

Use new output filenames; the runner refuses overwriting. Review the aggregate for confidentiality (including small cells) before sharing; raw rows and IDs are not included in its output. This runner does not verify permission, external provenance, role chronology or actual physical identity, so these need a separate owner-attested review. Invalid rows, duplicate sessions and cross-role identity overlaps must be investigated, not silently accepted. Counts of feature-ready and known outcome are separate from joint positive/negative counts; unknown/ineligible rows remain unscored. The output is a local feasibility census only; no model scoring or scientific acceptance. A later, separately frozen independent validation protocol must specify splits, sample sufficiency, metrics, uncertainty, baselines and thresholds.

Existing Korean, Jiaxing, Autosun and Hivemind requests are unsent drafts. Caltrans initial request was sent 10 December. This document does not send mail or claim source access.
