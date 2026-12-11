# Environment restart failure retained

After the execution environment restarted, an additional attempt at published commit `5b74a0b1a3b7d0a8ca9248a25b328c116443fb70` failed (parent exit 1, 24.066 s). Thermal preparation reported no Parquet engine; Charging preparation raised `ModuleNotFoundError: No module named thrift`. The previously installed dependencies were absent after the restart. No final success or revision attestation was produced for this attempt. This does not invalidate the two earlier completed receipts and is not a model accuracy result.

The full pinned `requirements-integration.txt` environment was reinstalled before the subsequent fresh current-main run. Output directories were not reused. See the separate current-main receipt for its result.
