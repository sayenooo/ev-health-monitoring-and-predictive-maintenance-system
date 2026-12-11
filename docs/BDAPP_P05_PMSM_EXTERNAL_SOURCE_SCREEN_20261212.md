# P0.5 — new traction-motor and PMSM source screen, 12 December 2026 KST

Metadata only; no new model performance or independent admission.

| Source | Evidence and limitation |
|---|---|
| Zhu et al., Engineering Research Express 8 (2026), 195403, https://doi.org/10.1088/2631-8695/aeaac5 | Publisher issue abstract reports end-of-line NVH inspection on 1000 NEV drive motors, motor-disjoint splits. Strong candidate for an owner-authorized production-line Motor A transfer; not in-service EV faults or Motor B longitudinal degradation. Raw access and rights not verified. No published author metrics claimed as ours. |
| Jung et al., Mendeley Data V1, https://doi.org/10.17632/rgn5brrgrn.1 | KAIST laboratory measured vibration and three-phase current, 1/1.5/3 kW PMSM, seeded coil/interturn shorts, same operating speed/load, 120 s acquisitions at 25.6/100 kHz respectively, CC BY 4.0 as shown on publisher record. Physical units and recording IDs require verification, capacity is not an identity proof. Different target from bearing condition; auxiliary stator-fault transfer only. |
| ESTOGU v2, https://doi.org/10.5281/zenodo.18222578 | Publisher search index reports measured vibration/current/voltage under grid/inverter-fed setups and seeded faults. Full landing page could not be opened in this screen. Metadata acquisition required; not yet admitted. |
| Simulink PMSM v2, https://doi.org/10.5281/zenodo.23367145 | Simulation, not physical evidence. Exclude from independent validation. |

Next: publisher metadata-only probe, no payload transfer. Verify license, exact version, file inventory, sizes/checksums and access. Metadata is not independent confirmation of physical unit identity. Do not tune exposed CORA/Paderborn or pool seeded stator labels with bearing outcomes. For any later auxiliary analysis predeclare held-out physical unit roles, channel/sampling constraints, separate fault taxonomy and baseline; no random windows. For Zhu request authorized raw NVH or owner-side evaluation, operating context and independently documented fault/inspection criteria, disjointness and permissions. No request sent by this increment. P0.5 WAITING_ACCESS. Frozen RC4 unaffected.

## Executed publisher metadata probe

[Run 48833700142](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48833700142), job 150154631805: HTTP 200 on both publishers. KAIST three ZIP sizes 1770529702 / 2542593919 / 2660440511 bytes (6973564132 bytes total), SHA-256 pins available in log. ESTOGU API returned CC BY 4.0 but empty file list; no payload access established. Artifact 16548316850. No archive bytes checked in that run. Follow-up central-directory probe caps HTTP range bytes at 4 MiB per archive; rejects full-body responses, checks publisher metadata pins and does not extract waveforms. Full SHA-256 verification remains open.

## First bounded archive inventory attempt

[Run 48834075078](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48834075078), job 150155974175, failed: all three archives returned BadZipFile; zero central directories inspected. This does not prove publisher archives are corrupt: zipfile may mask transport errors. Retain failure evidence (artifact 16549972037), add explicit bounded header/tail HTTP diagnostics, reject full-body responses without reading their payloads. No raw measurements, physical identity or new evaluation verified.

## Range diagnosis and alternate primary sources

[Run 48834308137](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48834308137), job 150156769449: six HTTP 403 responses (head and tail for each V1 archive), zero ZIP directories or signal payloads read. The original BadZipFile is consistent with transport failure, not demonstrated corruption. Preserve the failed receipt and do not bypass access restrictions.

The peer-reviewed KAIST Data in Brief article (https://pmc.ncbi.nlm.nih.gov/articles/PMC9957734/) points to version 5 (https://doi.org/10.17632/rgn5brrgrn.5), three motors and seeded winding faults. V5 metadata must be read independently; never assume V1 pins carry over. Another open auxiliary record, https://zenodo.org/records/13889418, describes measurements on a special dual three-phase PMSM under emulated interturn shorts. The publisher lists a 21.9 MB normal-condition MAT file and MD5 68c12378db1a4c1f8b9599a3d370a4bd. New bounded acquisition workflow verifies that exact MD5 and size and computes SHA-256; no signal parsing, model training or data retention in GitHub. Single special motor, no field EV or independent Motor A admission. This increment does not claim successful acquisition until execution receipt.

## Executed alternate acquisition

[Run 48835070787](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48835070787), job 150159504794, PASS. Original Zenodo MAT 21,868,833 bytes, MD5 68c12378db1a4c1f8b9599a3d370a4bd matched publisher; SHA-256 84febf7d90621a0875d4f55f3193d9e6206717e2a3874df8223dcd1983ca0bfd. MATLAB header confirmed; 56 files in CC BY 4.0 record. Temporary raw file removed. No signals parsed in acquisition.

KAIST V5 metadata HTTP 200: 1.0/1.5/3.0 kW archives 1770532508/2542599644/2660445808 bytes, SHA-256 3a7f64626b40cf7be46a220fabe4e62496b0a2700d0919bcf7f1205c97fa15aa / 5bb090bd7944974a9bcfa9e192e840e61d1bad561172b621670f7f4f8776c524 / 6cfd069bc23e9404b0dd0e9f46da1b773ef41c5370f6c8dbcde99de754008545. V5 differs from V1; payload unverified. Artifact 16550262660. Next schema/QC probe verifies the exact MAT bytes again, lists all 56 publisher entries, inspects numeric variables with bounded value count, retains only aggregate schema and finiteness counts. No channel inference or model fitting; P0.5 WAITING_ACCESS.

## Predeclared matched-load pilot

Publisher https://zenodo.org/records/13889418 describes a single special dual three-phase motor, 10 kHz synchronized measurements, stator currents, dq current/voltage, speed and position. Filename defines shorted turns (0 healthy), phase and dynamometer torque. Before reading additional fault signals, select six exact publisher-pinned records: healthy and one shorted turn phase U at 0, 20, 35 Nm. Verify full original MD5 and byte count, compute SHA-256, inspect schema and numeric QC only. One file per state/load; no replication at physical motor level. No model fitting, random window splitting, independent validation or claim of matching actual instantaneous speed without inspecting it. If compatible channels and speed alignment are confirmed, freeze descriptive features and evaluate at recording/load level; no claim of cross-motor generalization. Raw files temporary only.

## Executed first MAT schema and predeclared descriptive features

[Run 48835472564](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48835472564), job 150160921496: PASS_SCHEMA; 21 numeric vectors of 415001 samples, 8715021/8715021 finite; 56 MAT files, publisher inventory 1321803809 bytes. All six matched-load names and MD5s reconciled against this inventory. First schema was normal at 0 Nm only. Before opening fault features, fix nine actual speed bins [500,1000), ... [4500,5000), tracking error <=100 rpm, at least 10000 samples in each state/bin, exact 10 kHz grid tolerance 1e-7 s. Compute three-phase RMS mean per subsystem, normalized RMS range per subsystem, normalized subsystem RMS difference and phase-sum RMS. Report all comparable fault-minus-healthy deltas and counts, no spectral stationary assumption, no thresholds/model fitting. Nominal load and speed strata do not prove identical instantaneous operating conditions, independent repetitions or whole-vehicle performance. Synthetic sinusoid and tracking gate self-test; no raw waveform retention. P0.5 WAITING_ACCESS.

## Executed matched-load and speed-stratified results

[Matched schema run 48835844770](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48835844770), job 150162249247: six full original MAT payloads, publisher MD5 6/6, 52,290,126/52,290,126 finite numeric values, each 21 x 415001. [Feature run 48836226887](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48836226887), job 150163615254, PASS_DESCRIPTIVE. [Aggregate receipt](../reports/p05_pmsm_speed_stratified_20261212.json). Six recordings, 41.5 seconds each, observed 10 kHz time grid validated. 18/27 comparable speed/load bins; no missing feature values within retained pairs. Mean actual speed difference between states ranges approximately -11.82 to +8.24 rpm. Counts describe serial measurements, not independent observations.

| Feature | Positive fault-minus-healthy | Negative |
|---|---:|---:|
| RMS subsystem 1 | 18 | 0 |
| RMS subsystem 2 | 18 | 0 |
| Imbalance subsystem 1 | 17 | 1 |
| Imbalance subsystem 2 | 18 | 0 |
| Subsystem RMS difference | 17 | 1 |
| Phase sum RMS 1 | 0 | 18 |
| Phase sum RMS 2 | 5 | 13 |

Subsystem 2 imbalance differences range 0.024281 to 0.419926, depending on load/speed. Four features have consistent signs, not necessarily separable held-out distributions. No classifier, threshold, independent motor, causal fault inference or new acceptance. Research integrity and reviewed continuity passed on head 576d1d8; KAIST V1 range workflow failed as documented. P0.5 remains WAITING_ACCESS. Next exploratory comparison must be load-group-held-out on the six already exposed records, with all bins from each load kept together; no claim of independent confirmation or selection for deployment.
