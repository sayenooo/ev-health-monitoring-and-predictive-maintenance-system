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
