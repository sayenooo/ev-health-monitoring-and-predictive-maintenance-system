# Source input scenario

Run existing frozen-model input adapters from one manifest.

```bash
python scripts/run_source_scenario.py --manifest /path/scenario.json --output-dir /path/new-output
```

The manifest uses paths relative to its own directory.

```json
{
  "schema_version": "healthcar.source_scenario.v1",
  "sources": [
    {
      "id": "bmw-trip",
      "adapter": "battery",
      "manifest": "battery/input_manifest.json",
      "input": "battery/windows.csv",
      "archive": "HealthCar_Battery_Completed_Research_Package(2).zip"
    }
  ]
}
```

Supported adapter keys are `battery`, `battery_electrical`, `motor`,
`motor_prediction`, `motor_persistence`, `inverter`, `thermal` and `charging`. Each invokes the existing component command with its own input
manifest and original archive. Those commands retain their source restrictions,
model verification and causal runtime behavior. Add one entry per source asset
using the component input contracts documented in G5_*_NEW_INPUT.md.

Each source gets an isolated output directory and log. The aggregate receipt
binds submitted file hashes, the adapter script hash, component receipt and
result streams. Completed adapter receipts remain available for inspection after
a later failure. A failed scenario must be retried into a fresh directory.
The final summary is atomically published and blocks consumption after errors.
The report links each source receipt, where its availability and scope are recorded.

## Reproduce the archived research workflows

Use Python 3.12 and install `requirements-integration.txt`. Put the five
original ZIPs in a single directory. The command verifies their hashes and
prepares the documented source records automatically. Choose a new output
directory whose parent already exists.

```bash
python scripts/replay_g5_research_workflows.py \
  --packages-dir /path/to/original-archives \
  --output-dir /path/to/new-output
```

This executes the 18-source scenario, NASA laboratory SOH evaluation on
saved held-out forecasts, and Charging session-risk verification. A
successful run writes `workflows.json` after all three complete. Each stage
writes its own log. To run only the 18-source scenario, use
`scripts/replay_verified_source_sessions.py` with the same arguments.
NC2023 remains a separate research workflow.

The [combined replay evidence](../reports/g5_source_scenario_20261204/combined_workflows_replay.json)
records the reproduced source streams, NASA metrics and Charging output.
The [acceptance ledger](../reports/g5_source_scenario_20261204/acceptance_status.md)
describes the coverage and open criteria. On revision `cdd4c88`, 917 Python
tests and 91 simulated DOM checks passed. The Python run emitted five
existing escape-sequence warnings from `runtime_inventory.py`.
