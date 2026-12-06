"""Audit the NASA SOH replay against its frozen forecasts and delayed-label rule."""
import argparse
import json

import numpy as np
import pandas as pd

from healthcar.online_soh_adaptation import POLICIES, run_prequential

GROUP = ["heldout_cell", "horizon"]
KEY = GROUP + ["origin_cycle", "policy"]
DECISIONS = [
    "forecast_soh_pct", "used_radius_pp", "bias_correction_pp", "adapted",
    "lower_pct", "upper_pct", "matured_count", "latest_matured_target_cycle",
]


def audit(source, saved):
    replay = run_prequential(source).sort_values(KEY).reset_index(drop=True)
    pd.testing.assert_frame_equal(
        replay, saved.sort_values(KEY).reset_index(drop=True), check_dtype=False,
        rtol=1e-12, atol=1e-12,
    )
    assert len(replay) == len(source) * len(POLICIES)
    assert not replay.duplicated(KEY).any()
    for key, inputs in source.groupby(GROUP):
        rows = replay.loc[
            replay.heldout_cell.eq(key[0]) & replay.horizon.eq(key[1])
        ]
        targets = np.sort(inputs.target_cycle.to_numpy())
        counts = np.searchsorted(targets, rows.origin_cycle, side="right")
        np.testing.assert_array_equal(rows.matured_count, np.minimum(counts, 30))
        np.testing.assert_array_equal(
            rows.latest_matured_target_cycle,
            np.where(counts > 0, targets[counts - 1], np.nan),
        )
        np.testing.assert_array_equal(
            rows.adapted, (counts >= 20) & rows.policy.ne("source_fixed"),
        )

    prefixes = []
    for fraction in (0.35, 0.65, 0.85):
        cutoff = int(source.origin_cycle.quantile(fraction))
        future = source.target_cycle.gt(cutoff)
        changed_source = source.copy()
        changed_source.loc[future, "true_soh_pct"] -= 10.0
        changed = run_prequential(changed_source).sort_values(KEY).reset_index(drop=True)
        prefix = replay.origin_cycle.le(cutoff)
        pd.testing.assert_frame_equal(
            replay.loc[prefix, KEY + DECISIONS],
            changed.loc[prefix, KEY + DECISIONS], check_exact=True,
        )
        assert replay.loc[prefix, "adapted"].any()
        later_changes = (~prefix & changed.forecast_soh_pct.ne(replay.forecast_soh_pct)).sum()
        assert later_changes > 0
        prefixes.append(dict(cutoff_cycle=cutoff, changed_source_labels=int(future.sum()),
                             unchanged_prefix_rows=int(prefix.sum()),
                             later_changed_forecasts=int(later_changes)))
    return dict(status="PASS", source_rows=len(source), policy_rows=len(replay),
                cell_horizon_groups=source.groupby(GROUP).ngroups,
                adapted_rows=int(replay.adapted.sum()), prefix_checks=prefixes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_predictions")
    parser.add_argument("prequential_predictions")
    args = parser.parse_args()
    print(json.dumps(audit(pd.read_csv(args.source_predictions),
                           pd.read_csv(args.prequential_predictions)), indent=2))
