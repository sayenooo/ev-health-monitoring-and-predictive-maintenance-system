# HealthCar verification and acquisition — 11 December 2026

Verified code revision `2517bbcfcf86aa2703ffeeeeb0153993d126778c`. Local report and run-guide edits were present. Execution environment was Linux/Python 3.12.16. Execution on the student's Windows computer remains unverified.

| Check | Observed result |
|---|---|
| pytest | 1,132 passed, one warning, 32.12 seconds |
| Dashboard simulated DOM | 91 passed |
| Chromium 143 browser acceptance | 12 groups passed with Python-generated runtime inventory fixture |
| Final archive workflow | Exit 0, status passed |
| Original archives | Five original SHA-256 values matched |
| Source streams | 18/18 matched |
| NASA | Both policy CSV hashes matched |
| Charging | 560,329 results |
| Journals | 22 verified histories |
| Computational workflow | 147.43 seconds, batch archive processing |
| Full G5 / full G6 / independent EV | All false |
| Legacy _009 trees | Unavailable in the accessible workspace and saved-file search. Historical console text remains available. Original trees were not compared. |

## Data acquisition

- AITO follow-up was sent in the existing correspondence on 11 December. Gmail confirmed SENT. Eligible independent data remain pending.
- CALCE CS2_33 through CS2_38 were downloaded from the University of Maryland source links. Six ZIPs contain 152 XLSX files. ZIP CRC checks passed and SHA-256 values are recorded in the acquisition manifest. Capacity re-extraction and comparison remain pending.
- NASA's official PCoE page links to https://phm-datasets.s3.amazonaws.com/NASA/5.+Battery+Data+Set.zip . The download returned HTTP 403 in this environment, including alternate URL encoding attempts. Primary MAT acquisition remains open.
- INL screening found Leaf 5045 already recorded in the frozen development model, and Leaf 0356 already listed in the historical candidate protocol. These sources do not establish four additional eligible independent VINs.
- Charging candidates ACN-Data and CALSTART were reviewed at the metadata/documentation level. Compatible technical termination labels and availability clocks remain unconfirmed. Existing Caltrans correspondence has no received data in the reviewed search.
- Thermal pump/fan/flow and adjudicated failure data remain unconfirmed. Motor and Inverter searches surfaced simulation datasets, whose scope does not establish longitudinal measured traction-component fault evidence.

## Source references

- CALCE https://web.calce.umd.edu/batteries/data/
- NASA https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/
- AITO https://doi.org/10.3390/batteries12070245
- ACN https://ev.caltech.edu/dataset
- CALSTART https://livewire.energy.gov/ds/calstart/charging
- Simulation dataset https://data.mendeley.com/datasets/vhb4xptmhw/1
- Inverter simulation https://zenodo.org/records/21969226

New scientific acceptance remains unconfirmed. No model fitting, threshold adjustment or external score evaluation was performed in this verification.
