# HealthCar — consolidated PRISMA-style rapid evidence map (11 December 2026)

**PASS_SCOPED for documented bounded evidence mapping; P2.1 remains PARTIAL for a full systematic review.** The two capture processes differ. Keep their original denominators and distinguish bibliographic records, reports and physical cohorts.

## Search flow

```mermaid
flowchart TD
 A["Initial web capture: 40 records"] --> B["25 evidence records after grouping 15 linked manifestations"]
 B --> C["8 scope/type exclusions"]
 B --> D["17 retained for descriptive map"]
 D --> E["9 article texts accessed; 3 catalogues; 3 abstracts; 2 indexed descriptions"]
 F["Capped Crossref capture: 75 occurrences"] --> G["73 unique DOIs after 2 duplicates"]
 G --> H["52 title/type exclusions"]
 G --> I["21 candidates: retrieval attempted"]
 I --> J["7 accessible texts (selected sections inspected)"]
 I --> K["14 final eligibility unresolved: 2 publisher abstracts, 7 secondary abstracts, 5 indexed-only"]
 J --> L["6 scoped descriptive retentions"]
 J --> M["1 exclusion: measured evidence not shown"]
 D --> N["23 descriptive retained records across both pools; not 23 full-text studies"]
 L --> N
```

| Stage | Initial map | Crossref supplement |
|---|---:|---:|
| Captured occurrences | 40 | 75 |
| Within-pool consolidation | 15 | 2 |
| Records screened | 25 | 73 |
| Initial exclusions | 8 | 52 |
| Candidates/retained original map | 17 | 21 |
| Accessible article/manuscript texts inspected in part | 9 | 7 |
| Subsequent empirical-scope exclusions | 0 | 1 |
| Descriptive retained records | 17 (including limited-access evidence) | 6 |
| Unresolved supplementary final eligibility | n/a (descriptive original map only) | 14 |

## Bibliographic identity reconciliation

[Combined 98-row register](combined_evidence_register_20261211.csv) contains 25 original and 73 Crossref records. [Cross-pool crosswalk](cross_pool_bibliographic_crosswalk_20261211.json): 18 original DOI identifiers, 7 other identifiers; 1,825 normalized-title comparisons. Zero exact DOI/title matches; zero token-Jaccard flags at >=0.65. Additional targeted bibliographic searches recovered B02 10.1016/j.est.2026.123648, T04 10.1016/j.jclepro.2026.147637, M01 10.36001/phme.2016.v3i1.1577 and excluded control/energy publication identifiers. These checks support a working 98-record inventory, not definitive publication-version or cohort independence. No DOI invented for non-DOI records. Distinct preprint versions within the Crossref pool may share a study; they are excluded by type. Dataset overlap (PRONOSTIA, NASA, BMW, battery cohorts) remains a separate issue.

## Evidence synthesis and limitations

23 descriptive retained records across the two pools: 15 accessible article texts with selected sections inspected, 3 primary catalogue/software records, 3 abstracts, 2 indexed-only descriptions. The original nine accessed articles were retained in the prior descriptive map; no full formal eligibility claim is made for them. The supplementary six were retained only in scoped descriptive synthesis. Fourteen supplementary records remain unresolved and one excluded on inspected manuscript scope. One simulation manuscript screenshot failed. No full-text inclusion count for a systematic review; no formal validated risk-of-bias assessment; one AI-assisted screening pass; capped queries; no independent second reviewer; no meta-analysis.

Battery: cycle-life studies, vehicle-level diagnostic labels and weak labels represent different targets. Motor: vibration/current and insulation proxy studies are informative but laboratory/railway results do not prove field traction performance. Inverter: device-level degradation and simulated stress are not whole-EV fault prediction. Thermal: observed temperature forecasts and derived health scores do not demonstrate diagnosed cooling failure. Charging: laboratory circuit and disturbance diagnosis differ from transaction technical termination and actual in-session prefix prediction. Integrated IoT monitoring already exists; HealthCar's bounded contribution is the specific ten-task, baseline-aware and reproducible integration, not first-ever integrated monitoring.

## Defense wording (45 seconds)

"We used a PRISMA-style rapid evidence map, not an exhaustive systematic review. In the original search, 40 records were reduced to 25 and 17 were retained descriptively. A separate capped Crossref search retrieved 75 records, 73 unique DOIs; 21 advanced to retrieval, seven texts were accessible and six retained for scoped synthesis. Fourteen remain unresolved. Across the two pools, 23 records inform the descriptive map, with 15 accessible article texts examined in part. Their different signals, outcomes and evaluation domains motivate HealthCar's task-specific models, baseline comparisons and common traceable result contract. Prior integrated monitoring exists; independent field validation remains open."

Sources: [original map](README.md), [supplementary search](CROSSREF_SCREENING_20261211.md), [appraisal](crossref_methodological_appraisal_20261211.csv), [retrieval update](RECOVERY_20261211.md), [PRISMA 2020](https://www.prisma-statement.org/prisma-2020).
