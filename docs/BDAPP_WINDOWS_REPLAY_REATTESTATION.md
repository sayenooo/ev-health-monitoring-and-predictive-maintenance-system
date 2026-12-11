# Recheck the historical Windows _009 runs

P1.1 stays **BLOCKED** until the original saved directory is available. The November console transcript reported two matching runs. Reattestation requires the underlying receipt, both run trees and their saved stream files.

## Run on the machine with the retained evidence

From the repository root, using the local Python 3.12 environment, point the verifier at the directory containing `two_run_summary.json`, `original_run_1/` and `original_run_2/`:

```powershell
python scripts/verify_g5_two_run_receipt.py --output-root "C:\path\to\HealthCar_g5_two_runs_009"
```

If the original output used the historical Documents naming convention, the likely directory can be checked in one PowerShell invocation from the repository root (this is a candidate location, not a confirmed discovery):

```powershell
py -3.12 scripts/verify_g5_two_run_receipt.py --output-root (Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'HealthCar_g5_two_runs_009')
```

Use the original saved directory if it is elsewhere. Do not reconstruct it from the November console transcript or rename a fresh replay to `_009`. Share only the aggregate JSON output and exit code, not private stream files or raw ZIPs. The [12 December Linux replay](../reports/source_archive_replay_20261212.md) is separate evidence and cannot satisfy P1.1.

The CLI validates the root receipt first. It then uses the maintained [retained-tree verifier](../scripts/verify_g5_saved_receipt.py) to rehash the five saved component streams per run and compare their recorded provenance. Keep the originals on the local machine. The command only reads them and prints a scoped JSON result.

| Exit | Meaning |
| --- | --- |
| 0 | The retained receipt passes and the checked run trees match within the recorded engineering scope. |
| 1 | The run comparison returned a mismatch or a result outside the expected scope. |
| 2 | Evidence is missing, malformed or fails a scope or path check. |

A successful result covers the stored evidence. Fresh archive execution, original ZIP byte verification, independent execution identity and physical EV validation require separate evidence.

## Historical branches

| PR | Retained work |
| --- | --- |
| [#30](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/30) | [Windows integration and diagnostics at the final branch head](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/tree/27109271321d8d83993e90f4d9d525c4b4895f4a). Its archive and numerical investigations retain their historical context. |
| [#32](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/32) | [Original two-run receipt and read-only verification design](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/tree/4bdcf2f4229e835bde9b7132b63e1ed8d82d3dc8), now available through the command above. |

For a fresh five-archive replay use the [current run guide](BDAPP_FINAL_RUN_GUIDE_20261210.md).
