# Alternative charging source screen — 11 December 2026

Target remains technical termination after a 5/10/15-minute landmark and by minute 30 with prospective prefix measurements, complete competing-end/follow-up information, and disjoint physical network evidence. No surrogate outcome or cross-dataset row linkage permitted.

## Bolite New Energy
[Public release, immutable revision](https://github.com/bltrobin/Bolite-New-Energy-EV-Charging-Session-Analysis-Dataset/tree/94dd7beed3c1228001be913db9767c1a969a4b20), README and field dictionary inspected. Publisher reports 720 sessions, 39 JSON files, June–October 2025, approximately 15 s sampling, current/voltage/power and Unix-ms arrays. CC BY-NC-SA 4.0; academic-only investigation, no redistribution or commercial use assumed. No documented technical termination category, receipt time or stable anonymous physical charger/vehicle key; network independence not verified. Session-end SOC, transition markers, averages and degradation summaries are not prospective predictors without explicit availability evidence.

Actual first-file probe at pinned revision: data/0000.json blob b208e717dc8779d83a99ccb92340dfc1b2d20ce7; 15 records, 34 fields, all 15 arrays parsed as JSON and aligned in length, 11/15 timestamp sequences strictly increasing under finite numeric guard. No other payloads audited; no IDs or raw telemetry published. Not a full dataset census. Contact from publisher README: cwblt@bolite.cc. Request linked technical stop codes and event times, receipt/latency, active state, competing outcomes, grouping, and use permission if pursuing. No request sent.

## Other sources
- [Jiaxing Scientific Data](https://doi.org/10.1038/s41597-025-04982-1): 441,077 session records, 13 stations, termination reasons and start/end timestamps. Session-level release does not establish within-session prefix telemetry. Do not join to another release or infer independence.
- [South Korean Scientific Data](https://doi.org/10.1038/s41597-024-02942-9): authors describe OCPP collection of status/errors every 30 s, but published 16-column CSV has one row per session, without error labels or raw measurement stream. A possible owner request, not an admitted public source.
- [ACN-Data](https://ev.caltech.edu/dataset): measured current time series and EVSE identifier, but documented public field list does not establish compatible technical termination reason.
- [Caltrans reliability study](https://doi.org/10.1177/03611981241244798): researchers received session records including end type and OCPP session IDs; publicly available linked within-session measurements not established.

No dataset admission, model score, source modification, cross-network validation or P0.8/P0.9 closure. Existing Autosun sensitivity run 48747052824 remains independent of this screen.
