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

Supported adapter keys are battery, motor, motor_prediction, inverter, thermal
and charging. Each invokes the existing component command with its own input
manifest and original archive. Those commands retain their source restrictions,
model verification and causal runtime behavior. Add one entry per source asset
using the component input contracts documented in G5_*_NEW_INPUT.md.

Each source gets an isolated output directory and log. The aggregate receipt
binds submitted file hashes, the adapter script hash, component receipt and
result streams. Completed adapter receipts remain available for inspection after
a later failure. A failed scenario must be retried into a fresh directory.
The final summary is atomically published and blocks consumption after errors.
The report links each source receipt, where its availability and scope are recorded.

Battery laboratory SOH, NC2023 and Charging session risk are explicitly unsupported
by this initial common input command. Their existing independent workflows retain
their own status. Full G5 and independent EV acceptance remain open.

Validation on December 4 used five orchestration tests covering source isolation,
partial failure, timeout, recovery, changed inputs, duplicate identity and absent
archives, plus 36 existing warning/replay/recovery tests. All 41 passed.
The orchestration tests replace subprocess inference with fixtures. End-to-end
execution with original component archives and valid input manifests remains
required before accepting this milestone.
