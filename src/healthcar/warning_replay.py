"""Source-isolated grouping of already validated research result flags."""
from healthcar.event_identity import ordered_clock, RESULT_V2
from collections import Counter


MODES = ("sparse", "illustrative_contiguous")


class WarningTracker:
    """No new alert threshold, diagnosis, notification or physical risk.

    Sparse mode reports each result separately. Contiguous mode is an explicit
    engineering demonstration, not a calibrated physical-duration policy.
    Call only after the canonical task adapter validates the event.
    """

    def __init__(self, mode="sparse", clear_after=2):
        if mode not in MODES or type(clear_after) is not int or not 1 <= clear_after <= 100:
            raise ValueError("invalid warning replay policy")
        self.mode = mode
        self.clear_after = clear_after
        self._states = {}
        self.counts = Counter()

    def accept(self, result):
        ident, timing, pred, decision = (result[k] for k in ("identity", "timing", "prediction", "decision"))
        key = tuple(ident[k] for k in ("component", "asset_id", "source_id", "asset_type", "evidence_domain")) + (
            timing["time_basis"], result["task"], pred["target"], pred["unit"], pred["horizon"], pred["horizon_unit"])
        stamp = timing["as_of"]
        if stamp is None:
            raise ValueError("unknown assessment time")
        clock = ordered_clock(result)
        prior = self._states.get(key)
        if prior is not None and clock <= prior[0]:
            raise ValueError("duplicate or reversed warning clock")
        available = result["status"] == "available"
        if result["status"] not in ("available", "unavailable") or result["physical_failure_probability"] is not None:
            raise ValueError("unsupported result status or physical probability")
        review, notification = decision["review"], decision["notification"]
        if type(review) is not bool or type(notification) is not bool or notification and not review or not available and (review or notification):
            raise ValueError("invalid original decision flags")
        version = result["model"]["version"]
        old_version, episode, opened, quiet = prior[1:] if prior else (None, 0, False, 0)
        if available and old_version is not None and version != old_version and self.mode == "illustrative_contiguous":
            raise ValueError("model version changed within illustrative sequence")
        if available:
            old_version = version
        if self.mode == "sparse":
            transition = "unavailable" if not available else "review_observed" if review else "no_review_observed"
        elif not available:
            quiet = 0
            transition = "suspended_unavailable" if opened else "unavailable"
        elif review:
            quiet = 0
            if opened:
                transition = "review_continues"
            else:
                episode += 1
                opened, transition = True, "review_opened"
        elif opened:
            quiet += 1
            if quiet >= self.clear_after:
                opened, quiet, transition = False, 0, "review_closed"
            else:
                transition = "reassessing"
        else:
            transition = "no_review"
        self._states[key] = (clock, old_version, episode, opened, quiet)
        self.counts[transition] += 1
        self.counts["records"] += 1
        self.counts["original_notifications"] += int(notification)
        self.counts["original_reviews"] += int(review)
        out = {"schema_version": "healthcar.warning_replay.v1", "mode": self.mode,
                "identity": dict(ident), "task": result["task"], "target": pred["target"],
                "horizon": pred["horizon"], "horizon_unit": pred["horizon_unit"],
                "as_of": stamp, "time_basis": timing["time_basis"], "model_version": version,
                "transition": transition, "episode": episode or None if self.mode != "sparse" else None,
                "open": opened if self.mode != "sparse" else None,
                "unavailable_reason": result["unavailable_reason"],
                "original_review": review, "original_notification": notification,
                "recommendation": decision["recommendation"], "physical_failure_probability": None}
        # Role-aware playback is opt-in; preserve original v1 warning bytes.
        if result.get('schema_version') == RESULT_V2:
            out.update(schema_version='healthcar.warning_replay.v2', event_role=result['event_role'])
        return out
