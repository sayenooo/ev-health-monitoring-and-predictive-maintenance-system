"""Prospective per-profile Battery A count planning; no observations or model scoring."""
import json
import math

DESIGNS = ((3, 10), (30, 100), (60, 200), (100, 300), (150, 400), (200, 500))
ALPHA = 0.025


def distribution(n, p):
    if type(n) is not int or not 1 <= n <= 500:
        raise ValueError("n must be an integer from 1 to 500")
    if not 0 < p < 1:
        raise ValueError("p must be strictly between zero and one")
    return [math.comb(n, k) * p**k * (1-p)**(n-k) for k in range(n+1)]


def design(faults, controls):
    r0, f0 = distribution(faults, .70), distribution(controls, .10)
    r1, f1 = distribution(faults, .85), distribution(controls, .05)
    tp_min, fp_max = (7*faults+9)//10, controls//10
    # Conservative two-endpoint simultaneous coverage: alpha=.025 each.
    # Sentinel thresholds denote an impossible confidence demonstration.
    tp_conf = next((k for k in range(faults+1) if math.fsum(r0[k:]) <= ALPHA), faults+1)
    fp_conf = next((k for k in range(controls, -1, -1) if math.fsum(f0[:k+1]) <= ALPHA), -1)
    r_power = math.fsum(r1[tp_conf:])
    f_power = math.fsum(f1[:fp_conf+1])
    return dict(faults=faults, controls=controls, point_tp_min=tp_min, point_fp_max=fp_max,
                point_joint_probability=math.fsum(r1[tp_min:])*math.fsum(f1[:fp_max+1]),
                confidence_tp_min=tp_conf, confidence_fp_max=fp_conf,
                recall_confidence_power=r_power, fpr_confidence_power=f_power,
                joint_confidence_power=r_power*f_power)


def report():
    return dict(scope="hypothetical per-profile count planning only",
                assumed_recall=.85, assumed_fpr=.05, one_sided_alpha_each=ALPHA,
                independent_bernoulli_assumption=True,
                auc_ap_power_estimated=False, real_cohort_admitted=False,
                model_scored=False, original_gates_changed=False,
                designs=[design(n,m) for n,m in DESIGNS])


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, allow_nan=False))
