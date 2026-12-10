"""Opt-in research episode journal for one canonical result stream.

No new model thresholds, fault diagnosis or notification dispatch. Caller must
validate results with the canonical adapter and declare a source-specific gap.
The existing warning_replay contract and archive digests are unchanged.
"""
from copy import deepcopy
from datetime import datetime
from hashlib import sha256
import json
import math

from healthcar.event_identity import ordered_clock


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _digest(value):
    return sha256(_canonical(value).encode("utf-8")).hexdigest()


def _key(row):
    ident, timing, pred = (row[k] for k in ("identity", "timing", "prediction"))
    return [ident[k] for k in ("component", "asset_id", "source_id", "asset_type", "evidence_domain")] + [
        timing["time_basis"], row["task"], pred["target"], pred["unit"], pred["horizon"], pred["horizon_unit"]]


class EpisodeJournal:
    """Single-stream, deterministic journal; gap units are seconds or recorded cycles.

    Only a consecutive run of available non-review observations can close an
    episode. An open episode across missing data is unresolved, not healthy.
    Exact retry of the most recent event is idempotent; older arrivals reject.
    Retain accepted input records in an external durable store for recovery.
    """

    def __init__(self, *, max_gap, clear_after=2):
        if type(max_gap) not in (int, float) or not math.isfinite(max_gap) or max_gap <= 0:
            raise ValueError("explicit positive finite max_gap required")
        if type(clear_after) is not int or not 1 <= clear_after <= 100:
            raise ValueError("invalid clear_after")
        self.max_gap, self.clear_after = max_gap, clear_after
        self._key = self._clock = self._version = self._last_digest = self._last = None
        self._episode = self._opened_at = None
        self._quiet = 0
        self._serial = 0
        self._records = 0

    def accept(self, row):
        """Return (journal event, appended). No mutation on rejected input."""
        key = _key(row)
        if self._key is not None and key != self._key:
            raise ValueError("different result stream")
        clock = ordered_clock(row)
        stamp = clock[0]
        if isinstance(stamp, datetime):
            if stamp.tzinfo is not None:
                raise ValueError("unexpected timezone on source clock")
        elif type(stamp) not in (int, float) or not math.isfinite(stamp) or stamp < 0:
            raise ValueError("invalid source clock")
        status = row["status"]
        available = status == "available"
        review, notice = (row["decision"][k] for k in ("review", "notification"))
        version = row["model"]["version"]
        if (status not in ("available", "unavailable") or row["physical_failure_probability"] is not None
                or type(review) is not bool or type(notice) is not bool or notice and not review
                or not available and (review or notice)
                or available and (not isinstance(version, str) or not version.strip())
                or available and row["unavailable_reason"] is not None
                or not available and not row["unavailable_reason"]):
            raise ValueError("invalid canonical decision")
        digest = _digest(row)
        gap = False
        if self._clock is not None:
            previous = self._clock[0]
            if isinstance(stamp, datetime) != isinstance(previous, datetime):
                raise ValueError("source clock type changed")
            if clock == self._clock:
                if digest == self._last_digest:
                    return deepcopy(self._last), False
                raise ValueError("conflicting event at same source clock")
            if clock < self._clock:
                raise ValueError("out-of-order source clock")
            elapsed = (stamp - previous).total_seconds() if isinstance(stamp, datetime) else stamp - previous
            gap = elapsed > self.max_gap
        if available and self._version is not None and version != self._version:
            raise ValueError("model version changed; use separate journal")
        episode, opened, quiet, serial = self._episode, self._opened_at, self._quiet, self._serial
        if gap:
            quiet = 0
        closed = False
        if not available:
            quiet = 0
            transition = "suspended_unavailable" if episode else "unavailable"
        elif review:
            quiet = 0
            if episode:
                transition = "review_resumed_after_gap" if gap else "review_continues"
            else:
                serial += 1
                episode = _digest([key, serial, row["timing"]["as_of"], row.get("event_role")])
                opened = row["timing"]["as_of"]
                transition = "review_opened"
        elif episode:
            # First observed clear after a gap starts a new run; no inferred
            # clear samples inside the gap. A one-sample policy still requires
            # a later observation after the gap before closure.
            if gap:
                transition = "suspended_gap"
            else:
                quiet += 1
                closed = quiet >= self.clear_after
                transition = "review_closed" if closed else "reassessing"
        else:
            transition = "no_review_observed"
        record = {
            "schema_version": "healthcar.episode_journal.v1",
            "scope": "research_only_uncalibrated_grouping",
            "stream_key": deepcopy(key), "input_sha256": digest,
            "sequence": self._records + 1, "as_of": row["timing"]["as_of"],
            "event_role": row.get("event_role"), "model_version": version,
            "episode_id": episode, "opened_at": opened,
            "closed_at": row["timing"]["as_of"] if closed else None,
            "transition": transition, "episode_open": episode is not None and not closed,
            "gap_exceeded": gap, "clear_streak": quiet,
            "original_review": review, "original_notification": notice,
            "recommendation": row["decision"]["recommendation"],
            "unavailable_reason": row["unavailable_reason"],
            "physical_failure_probability": None,
        }
        self._key, self._clock = key, clock
        if available:
            self._version = version
        self._episode, self._opened_at, self._quiet = (None, None, 0) if closed else (episode, opened, quiet)
        self._serial = serial
        self._records += 1
        self._last_digest, self._last = digest, deepcopy(record)
        return record, True


def replay_episode_journal(records, *, max_gap, clear_after=2):
    """Reconstruct state from ordered retained inputs; compare journal bytes externally."""
    journal = EpisodeJournal(max_gap=max_gap, clear_after=clear_after)
    outputs = []
    for record in records:
        event, appended = journal.accept(record)
        if appended:
            outputs.append(event)
    return journal, outputs
