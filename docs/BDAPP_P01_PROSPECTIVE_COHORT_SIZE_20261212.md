# Battery A prospective independent cohort size — 12 December 2026

Planning only, not a new experiment or an admission decision. The frozen model, strict profile thresholds, and original point gates (recall >=70%, FPR <=10%, ROC-AUC >=0.75, AP above prevalence) remain unchanged. Existing historical minimum of 3 faults and 10 controls per compatible profile is a count floor, not adequate evidence of precision. Brand2 remains internally infeasible.

## Method

For a single compatible profile, assume independent physical EV/pack outcome units, one fixed decision each, independent positive and control samples, hypothetical true recall .85 and FPR .05. These are design alternatives, not measured HealthCar results. Compute exact binomial probabilities of meeting the original point gates and, separately, demonstrating both endpoints against their null boundaries (recall .70, FPR .10) with one-sided alpha .025 per endpoint (Bonferroni simultaneous coverage at least 95%). Multiply marginal probabilities only under the stated independence assumption. No multiple-profile or AUC/AP power calculation; no guarantee of overall acceptance. Correlated packs, clustered fleets, abstentions, uncertain outcomes, or incompatible profiles can invalidate the calculation.

The calculation was executed independently with SciPy binomial survival/CDF functions in the working environment; six scenario outputs below. The standard-library reproduction script and pytest cases are committed for independent verification.

| Faults | Controls | Point gate min TP / max FP | Probability both point gates | Confidence min TP / max FP | Probability both confidence demonstrations |
|---:|---:|---:|---:|---:|---:|
| 3 | 10 | 3 / 1 | 56.12% | impossible | 0% |
| 30 | 100 | 21 / 10 | 97.90% | 27 / 4 | 14.02% |
| 60 | 200 | 42 / 20 | 99.80% | 50 / 11 | 50.12% |
| 100 | 300 | 70 / 30 | 99.98% | 80 / 19 | 82.25% |
| 150 | 400 | 105 / 40 | 100.00% (rounded) | 117 / 28 | 96.14% |
| 200 | 500 | 140 / 50 | 100.00% (rounded) | 153 / 36 | 98.70% |

## Prospective recruitment implication

Among these illustrative designs, 100 independently adjudicated fault vehicles and 300 eligible normal controls **per compatible profile** are the first design above 80% joint confidence-demonstration probability. 150/400 gives a stronger planning option. These are not mandatory new project thresholds, not minimum mathematical sample sizes, and not pooled across profiles. Request aggregate counts from the data custodian first; do not fabricate or relabel assets to reach counts, tune frozen thresholds, or inspect outcomes while selecting the evaluation cohort. If fewer eligible cases are available, report uncertainty and limited scope. Confidence analysis supplements rather than replaces the original decision rules; independence and AUC/AP remain separate gates.

Reproduce from the repository root:

```bash
python scripts/plan_battery_a_cohort_size.py
python -m pytest -q tests/test_battery_a_cohort_size.py
```

P0.1 PARTIAL / P0.2 NOT_ACCEPTED. No real cohort received, model scored, scientific acceptance or RC4 modification.
