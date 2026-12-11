# P1.5 — INL individual retained forecast reconstruction

On pinned main 55e2e1dc534cf9f12a6509309a249e52454ea497, the individual INL forecast and measurement tables are available in components/battery/ev_validation/reference/capacity/. This supersedes the earlier statement that individual INL forecast values had not been recovered.

Independent arithmetic reconstructed each prediction from the first two dated capacity measurements and the frozen half-local extrapolation (weight 0.5). The third measurement was used only as evaluation target. Interval radius is frozen q=7.236376907194561 pp times sqrt(horizon_days/365), converted into Ah by rated capacity. Joined all 12 retained measurements and 4 historical forecasts by VIN, model, dates and rated capacity. 58/58 comparisons passed at absolute tolerance 1e-10, including 48 row-level values/coverage and ten aggregate values. Separate reproducible script [audit_inl_retained_capacity.py](../scripts/audit_inl_retained_capacity.py) checks five pinned Git blobs and reproduces the same arithmetic. The INL step in [CI run 48757942526](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48757942526) completed successfully.

| Vehicle model | Horizon days | Absolute error Ah | Persistence error Ah |
|---|---:|---:|---:|
| Ford Focus Electric | 304 | 0.8815126050 | 4.1000 |
| Chevrolet Spark | 406 | 0.0457831325 | 2.4000 |
| Kia Soul EV | 216 | 3.0360 | 6.6000 |
| Mercedes B-Class | 333 | 5.2516129032 | 3.7000 |

MAE 2.3037271601994913 versus 4.1999999999999975 Ah, relative reduction 45.1493533286%; macro MAE 2.73957255513934 versus 5.715136476426795 pp. Coverage 4/4; mean width 13.357348513310553 pp, maximum 15.263978978780418 pp. Three vehicles improve; one worsens. Historical summary exact.

PASS_SCOPED for retained-transcription forecast reconstruction, not new original PDF verification, model selection reproduction from all development measurements, fresh VIN evidence, live SOH prediction, or independent physical failure validation. Original eight-VIN plan remains incomplete. No raw VINs duplicated in new receipts. P1.5 remains partial pending v14 reproduction and final documentation/binary consistency.
