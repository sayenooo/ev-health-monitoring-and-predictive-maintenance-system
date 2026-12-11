# McMaster thermal source identifier reconciliation — 12 December 2026 KST

The acquired archive and README were verified against the Borealis v1.0 catalog for DOI **10.5683/SP3/THZTJC**, including publisher MD5 and locally computed SHA-256. The immutable [inventory receipt](../reports/p07_mcmaster_thermal_inventory_20261212.json) and [archive receipt](../reports/p07_mcmaster_thermal_archive_20261212.json) retain that evidence. The README internally names a different DOI, 10.5683/SP3/UYPYDJ. Do not silently edit that publisher file or its recorded hash.

Cross-check of public primary sources on 12 December 2026 KST:

- [Naguib et al., Communications Engineering 2025, Data availability / Code availability](https://doi.org/10.1038/s44172-025-00409-2): both sections explicitly identify THZTJC as the source of the thermal fault study.
- [McMaster Battery Research Group dataset catalog](https://battery.mcmaster.ca/research/datasets-and-algorithms/): THZTJC is the 2025 SBLimotive air-cooled battery pack thermal-fault release; UYPYDJ is the 2023 Samsung 30T fast-charge/aging release.
- [NLM Dataset Catalog entry for UYPYDJ](https://datasetcatalog.nlm.nih.gov/dataset?q=0000135884): independently describes Samsung 30T cell aging, not the SBLimotive pack fault experiment.

Disposition: use THZTJC in HealthCar citations and acquisition manifests. UYPYDJ is a distinct dataset, not an equivalent identifier; the internal README DOI is inconsistent with its catalog and linked paper. This appears to be a documentation error; publisher correction has not been requested or confirmed. Do not acquire or combine UYPYDJ under the thermal protocol. No raw source files modified, no new training or acceptance. Prior checksum and scientific receipts remain unchanged.

The paper's residual-based fault thresholds are not production CUPRA coolant-inlet limits. P0.7 remains PARTIAL; original OEM channel applicability, event labels and independent field validation are unresolved.
