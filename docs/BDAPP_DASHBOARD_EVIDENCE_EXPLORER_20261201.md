# BDAPP Dashboard — published metrics and saved output explorer (2026-12-01)

**57/57 logic checks passed on exact committed GitHub source using a simulated DOM.** Not a browser-rendering or ML pipeline acceptance result.

Dashboard blob: `440e081c96bbb3995cac2a8e6d3bdefe6904961a`; test blob: `cad5cc5ea692c0a8103fdd0baca74859d3b135d2`; manifest blob: `6f2a6e79b7ed8d92b6e653bffb2b31441532b587`; provenance blob: `c911d773cb59688c34fcc28c1383d28387752ce4`.

## Added evidence
- Ten published lower-is-better comparison pairs with independent scales and original units. BMW and PRONOSTIA negative comparisons are retained. Thermal 30/60/120 s errors and interval coverage come from the original component report. Percent changes are computed from the rounded printed operands; no new evaluation was performed.
- Fifteen unchanged representative event payloads from ten versioned replay files. The explorer adds source excerpt identifiers and Git blob references, not new model values. It retains eleven task types, eleven available and four unavailable estimates, two review flags, zero notifications. These are sparse archived examples, not contiguous trajectories.
- The NASA SOH observation remains an origin observation; controlled-current expectation belongs to Charging A; technical session termination is not physical EV fault risk. Assets, source clocks and model versions remain distinct.
- Independent physical EV acceptance, full G5/G6 and actual saved inventory reattestation remain open. No raw archive, model, threshold or acceptance flag changes.

## Regression
- PASS: Exact ten A/B rows match closure ledger
- PASS: Initial ten cards
- PASS: Battery filter
- PASS: Battery Monitoring
- PASS: Battery Prediction
- PASS: Motor filter
- PASS: Motor Monitoring
- PASS: Motor Prediction
- PASS: Inverter filter
- PASS: Inverter Monitoring
- PASS: Inverter Prediction
- PASS: Thermal filter
- PASS: Thermal Monitoring
- PASS: Thermal Prediction
- PASS: Charging filter
- PASS: Charging Monitoring
- PASS: Charging Prediction
- PASS: Reset filters
- PASS: Valid structure
- PASS: Reject failed status
- PASS: Reject wrong schema
- PASS: Reject wrong mode
- PASS: Reject blocked
- PASS: Reject malformed blocked flag
- PASS: Reject unbound
- PASS: Reject full integration inflation
- PASS: Reject G5/G6 inflation
- PASS: Reject external EV inflation
- PASS: Reject physical failure inflation
- PASS: Reject missing component
- PASS: Reject duplicate component
- PASS: Reject aggregate mismatch
- PASS: Reject negative count
- PASS: Reject fractional count
- PASS: Reject missing count
- PASS: Reject notifications on unavailable
- PASS: Reject bad hash
- PASS: Local file renders five rows
- PASS: Invalid JSON clears stale data
- PASS: Oversized file rejected before read
- PASS: Read error remains unavailable
- PASS: Clear selection
- PASS: New selection wins over delayed valid file
- PASS: New selection wins over delayed read failure
- PASS: Ten published baseline pairs
- PASS: All comparisons have valid positive same-unit operands
- PASS: Original saved events match exactly
- PASS: 15 original samples, 4 unavailable and 11 tasks
- PASS: Original flags are not invented
- PASS: Source sample starts on unavailable BMW warmup
- PASS: Next sample uses actual BMW available record
- PASS: Previous sample returns to warmup
- PASS: Thermal prediction has three horizon comparisons
- PASS: Motor monitoring correctly lacks baseline pair
- PASS: Charging expectation belongs to Monitoring A
- PASS: Battery prediction retains lab clock and origin observation
- PASS: All filters restore comparisons and samples

Reproduction: `node demo/bdapp/run_checks.mjs`. The suite checks DOM logic with a test double and compares embedded event payloads with repository JSONL; it does not rehash the private original full archive streams. Real browser acceptance is still pending.
