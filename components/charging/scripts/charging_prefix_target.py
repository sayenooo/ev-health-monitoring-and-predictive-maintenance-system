"""Retrospective target construction for the fixed Charging B landmark protocol.

Outcome reports are deliberately separate from causal features. This module
does not authenticate upstream clocks or completeness claims, train a model,
or equate the reported technical termination code with physical failure.
"""
from datetime import datetime, timedelta, timezone

LANDMARKS = (5, 10, 15)
FLAGS = ("is_full_charge", "is_user_stop", "is_nonsystem_fault",
         "is_system_issue", "is_EV_fault", "is_other_fault")
TECHNICAL = frozenset(FLAGS[2:5])

def clock(value):
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError("offset-aware timestamp required")
    # The frozen horizons are elapsed durations, including across DST changes.
    return value.astimezone(timezone.utc)

def target_at_landmark(session_id, start, issue, active_confirmed,
                       completion, complete_through, evaluation_cutoff):
    """Return eligible target 0/1, or an explicit unknown/ineligible state.

    complete_through is a source-backed event ascertainment watermark, not a
    measurement clock. Reports arriving after evaluation_cutoff are unavailable.
    A terminal competing event ends the risk window. If no terminal event is
    observed by start+30, a documented complete event feed through that time
    is required. A late or unknown report is never relabeled a normal control.
    """
    start, issue, cutoff = map(clock, (start, issue, evaluation_cutoff))
    if not isinstance(session_id, str) or not session_id.strip():
        raise ValueError("session identity required")
    if issue-start not in tuple(timedelta(minutes=m) for m in LANDMARKS):
        raise ValueError("invalid landmark")
    horizon = start + timedelta(minutes=30)
    if cutoff < issue:
        raise ValueError("evaluation cutoff precedes issuance")
    watermark = None if complete_through is None else clock(complete_through)
    if watermark is not None and watermark > cutoff:
        raise ValueError("completeness exceeds evaluation cutoff")
    def result(status, reason, target=None):
        return dict(status=status, reason=reason, target=target,
                    horizon_s=int((horizon-issue).total_seconds()))
    if active_confirmed is not True:
        return result("ineligible", "activity_not_confirmed_at_issue")
    if completion is not None:
        if completion.get("session_id") != session_id or clock(completion["start"]) != start:
            raise ValueError("completion identity mismatch")
        end, reported = map(clock, (completion["end"], completion["reported_at"]))
        if end <= start or reported < end:
            raise ValueError("invalid completion clocks")
        # A future report cannot supply an outcome, even if its event was earlier.
        if reported > cutoff:
            return result("unknown", "completion_not_yet_reported")
        if end <= issue:
            return result("ineligible", "terminal_event_at_or_before_landmark")
        flags = [completion.get(f) for f in FLAGS]
        if any(type(x) not in (bool, int) or x not in (0,1) for x in flags) or sum(flags) != 1:
            return result("unknown", "unmapped_or_ambiguous_end_code")
        if end <= horizon:
            name = FLAGS[flags.index(1)]
            return result("eligible", "technical_termination" if name in TECHNICAL
                          else "competing_termination", int(name in TECHNICAL))
        # A later terminal record establishes only that endpoint, not completeness
        # of an unobserved event feed. Demand the same horizon ascertainment.
    if cutoff < horizon or watermark is None or watermark < horizon:
        return result("unknown", "incomplete_horizon_ascertainment")
    return result("eligible", "no_technical_termination_in_horizon", 0)
