# HealthCar BDAPP — final research release audit, 9 December 2026

Reviewed main `9f44a27f59b3b646dd9042ff3b8232d09ed092e9`. PR #72 research CI 48254658625 succeeded and was squash merged; post-merge CI 48257200286 also succeeded. The current declared research prototype is engineering-complete within its tested archive scope. The six original plans, ten A/B research studies and all five C1–C6 research packages remain reconciled in [the research-scope closure](BDAPP_RESEARCH_SCOPE_CLOSURE_20261208_RU.md). This audit reviews repository inventories, retained evidence, branch dispositions and CI; it does not re-execute training or every branch's code.

## Verified release evidence

| Evidence | Status |
|---|---|
| 5 pinned original archives | SHA-256 unchanged after uninterrupted replay |
| 18 actual source streams | All historical output hashes match; 10,957 results |
| NASA delayed-feedback SOH | 7,136 policy rows, both historical CSV digests match |
| Charging A/B actual runtime | 560,329 normalized results; combined historical digest match |
| Uninterrupted workflow | 96.8257 s; all stages complete; report published after checks |
| Invalid preflight cases | Missing/corrupt ZIP, wrong reference inventory, existing output rejected |
| Current main research CI | PASS, run 48257200286 |
| Browser | Historical tested December revision only; physical-phone and new-revision browser reattestation not claimed |

[Continuous replay receipt description](../reports/g5_uninterrupted_pinned_runtime_20261209/README.md) and [full Charging evidence](../reports/charging_full_runtime_20261209/README.md) supersede the OPEN_RERUN entries in the December 8 closure only for this pinned alternative execution. Global full acceptance and independent EV validation remain false. Original Parquet-focused additional candidate metrics, independent field cohorts, legacy _009 saved-output reattestation, current-revision full stage-failure recovery and Windows process-tree cleanup remain separate limitations.

## Open-branch dispositions

19 open PRs were inventoried after merging #72. The changed-file lists of all 19 were inspected; not a line-by-line validation of all experimental code. The earlier [M02 review](BDAPP_BRANCH_RESOLUTION_20261208.md) remains historical. The following decisions preserve provenance and avoid obsolete code merges.

| PR | Reviewed head | Decision |
|---|---|---|
| #5 | 52d4e26223b963cebed76cc034218959ed37f1bd | Retain historical branch. Port three reports with provenance, not old demo/runner implementation. |
| #7 | 6f4ccb7c82a8d088c7460b042fa037659e079151 | Changan field data audit; retain for authorized source acquisition. |
| #8 | 12fd8383384e977c24922d9cb2df690084b8d965 | Xie swap-pack source QA; retain, no passenger-EV admission. |
| #9 | 4302d7c4575ac4c2911b2332c83c071d4bdb0bfc | Cao/DTI metadata; retain, no blind-cohort claim. |
| #10 | 3813d79f5fb8ec7bc1226e6b7efe5915a8881ed2 | CLOSED as superseded; all four files present through #48. Example identical, original tests retained, main adds Xie exclusions and strict JSON tests. Closure comment posted; no branch deletion. |
| #11 | 4226dc2d1f5930df91295ae20e04ef457fdb4ab9 | TUM/Bilfinger lineage and scope-specific experiments; retain, no independent-cohort promotion. |
| #12 | d4fad6b2451d5290a15d1af95270ae5ba680607e | Four-bus proxy and RWTH inventory; retain separate task. |
| #13 | 7e509f54eb988ebb91725e458d3766b4825b2fbb | 846-EV partial-dQ proxy; retain exploratory task, not measured pack SOH. |
| #30 | 27109271321d8d83993e90f4d9d525c4b4895f4a | Windows legacy integration; do not overwrite current main. |
| #31 | 1115c47717451b3b42ccd0bed65a09fd81f1c30d | Battery external-source and v11 audits; retain distinct evidence. |
| #32 | 4bdcf2f4229e835bde9b7132b63e1ed8d82d3dc8 | Legacy receipt reattestor, requires actual _009 output trees. |
| #33 | c0e1c75cfb7cea74dd1c59fbd16b16a777161b92 | Frozen development fitting; retain protocol. |
| #34 | ce2c3bdac99a7494949acb1186b734a94f8d16cb | Brand2 processed replay; retain research only. |
| #35 | 93d326756055ff1804d6292c197e6ef8d4b08cf0 | Brand3 public-source fit; retain research only. |
| #36 | e48db9ee90836712820e819466a3c21e051c0915 | Brand1 original-source and three-profile verification; retain. |
| #37 | a39a4cada3fa0014d2b65cb0040dadecf01558d0 | v11 model replay and numerical boundaries; no deployment promotion. |
| #38 | 22816be1eeac21fb606d22464f82dea929fe5888 | v12 negative pooled experiment; preserve. |
| #39 | 243d5a98c0eda0fa018fd2712a5b3e8594a3499d | v13 exploratory transients; brand2 recall gate not met; preserve. |
| #53 | a4c2f0411e9f62df7c2fd9c485c386b491bddd11 | Presentation draft predates current completion evidence; defer until report synchronized, do not merge old README. |

18 prior PRs remain open after #10 closure. A branch can contain unique research evidence without blocking the bounded main release. No raw source, frozen model or threshold was changed in this audit. No branch was deleted. The three copied November reports preserve historical text, with provenance annotations: [pinned archives](../reports/pinned_archive_audit_20261112/README.md), [12-step run](../reports/g5_full_replay_20261112/README.md), [cross-Python comparison](../reports/g5_cross_python_replay_20261112/README.md). Their 932,928 runtime records are a different historical workload, not the December 18-stream scenario or new execution.

## Final documentation decision

The English academic report now includes all eight additional study results, v2 event roles, the full Charging run, continuous 9 December invocation, and separate historic/current CI and failure scopes. This is a report candidate, not instructor approval or independent field validation. Next delivery work: review actual course rubric, synchronize demonstration and defense against this evidence, and reproduce any additional engineering acceptance explicitly requested. Do not keep tuning exposed test cohorts in order to manufacture positive results.
