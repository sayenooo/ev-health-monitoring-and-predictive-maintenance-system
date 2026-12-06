# G5/G6 acceptance review

Verified research scope is the declared Linux archive scenario with 18 source streams, plus the NASA laboratory SOH and frozen Charging session-risk companion workflows.

| Requirement | Evidence | Review result |
|---|---|---|
| Source manifest, identity, clocks and model provenance | [Combined replay](combined_workflows_replay.json), [source results](source_results.md) | Demonstrated for declared sources |
| Repeated source and companion execution | [Full companion recovery](full_companion_fault_recovery.json) | Matching source results and companion output hashes |
| Missing, invalid, duplicate and reversed inputs | [Duplicate and missing recovery](duplicate_missing_recovery.json), [delayed observation](expanded_scenario_delayed_observation.json), [integrity failure](expanded_scenario_recovery.json) | Covered scenarios rejected invalid input |
| Stage failures, timeouts and recovery | [Combined failure tests](combined_failure_propagation.json), [full companion recovery](full_companion_fault_recovery.json), [source timeout](expanded_scenario_timeout.json) | Covered failure paths stop publication and recover |
| Causal availability and source isolation | [NASA timing](nasa_soh_replay_timing.json), [warning lifecycle](archive_warning_lifecycle.json) | Demonstrated in audited paths |
| Runtime measurement | [Combined timing](combined_workflow_timing.json) | Workload and hardware recorded |
| Readable results and demonstration | [Source results](source_results.md), [browser acceptance](archive_dashboard_browser.json), [dashboard](../../demo/bdapp/index.html) | Archive summary and browser checks completed |
| Hosted regression checks | [Research checks](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/47529046718) | Python 3.11, Python 3.12 and battery checkpoint successful |

The hosted runs above checked commit c2275933f184294c973a99e8396a906a071f5bd0. Subsequent commits recorded evidence.

## Release state and limits

PR #43 and PR #44 were merged into main on 6 December 2026. Main commit fa0160a5c91d6ba697cd31583c826eb803580b61 passed the post-merge research workflow, including Python 3.11/3.12 and the battery checkpoint. [Post-merge CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/47629148353).

The evidence supports the listed research scenarios. Broader sessions, independent physical-EV fault validation, Windows process-tree cleanup and physical-phone testing retain their recorded limitations. The plan does not make Windows or physical-phone testing independent conditions for the declared Linux research scenario.

Engineering acceptance for the declared Linux archive research scenario is complete under the G5/G6 prototype checklist. The completed scope covers the 18-source scenario, companion workflows, reproducible reports and the tested offline dashboard. Existing global full-acceptance and scientific-validation flags retain their broader meanings and remain false. This decision does not close independent physical-EV validation or the entire academic project plan.
