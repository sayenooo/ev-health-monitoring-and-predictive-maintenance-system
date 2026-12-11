"""Research-only prefix feature builder. Never returns a probability or diagnosis."""
from datetime import datetime, timezone
import math

LANDMARKS_MINUTES = (5, 10, 15)
SIGNALS = ("current_a", "voltage_v", "power_kw", "soc_pct")
MAX_AGE_SECONDS = 120
MIN_OBSERVATIONS = 3

def _clock(value):
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError("offset-aware datetime required")
    # Compare physical instants: same-ZoneInfo subtraction uses wall time across
    # DST transitions, and repeated local times can collapse dictionary keys.
    return value.astimezone(timezone.utc)

def build_prefix(session_id, start, issue, active_confirmed, readings):
    """Include only measured AND received samples known at a fixed landmark.
    Caller must supply session activity independently known at issue.
    Unknown/late observations do not become zero. No outcome fields are used.
    """
    start, issue = _clock(start), _clock(issue)
    elapsed = (issue-start).total_seconds()
    if elapsed not in tuple(60*m for m in LANDMARKS_MINUTES):
        raise ValueError("issue is not a frozen landmark")
    if not isinstance(session_id, str) or not session_id.strip():
        raise ValueError("session identity required")
    def unavailable(reason):
        return {"status":"insufficient_data","reason":reason,"features":None,
                "probability":None,"remaining_horizon_s":int(1800-elapsed)}
    if active_confirmed is not True:
        return unavailable("session_activity_not_confirmed_at_issue")
    known = {}
    for row in readings:
        if row.get("session_id") != session_id:
            continue
        received = _clock(row["received_at"])
        if received > issue:
            continue
        measured = _clock(row["measured_at"])
        if measured > received or measured < start:
            raise ValueError("invalid known measurement clock")
        if measured in known:
            raise ValueError("duplicate known sample timestamp")
        known[measured] = row
    items = sorted(known.items())
    if len(items) < MIN_OBSERVATIONS:
        return unavailable("insufficient_observations")
    if (issue-items[-1][0]).total_seconds() > MAX_AGE_SECONDS:
        return unavailable("stale_prefix")
    # No gaps above the frozen limit, including the beginning of the prefix.
    clocks = [start]+[t for t,_ in items]+[issue]
    if any((b-a).total_seconds()>MAX_AGE_SECONDS for a,b in zip(clocks,clocks[1:])):
        return unavailable("prefix_gap")
    result = {"elapsed_s":int(elapsed),"sample_count":len(items)}
    for signal in SIGNALS:
        vals=[]
        for _, row in items:
            v=row.get(signal)
            if type(v) not in (float,int) or not math.isfinite(v):
                return unavailable("missing_or_nonfinite_"+signal)
            if signal=="soc_pct" and not 0<=v<=100:
                return unavailable("invalid_soc")
            vals.append(float(v))
        result[signal+"_latest"]=vals[-1]
        result[signal+"_mean"]=math.fsum(v/len(vals) for v in vals)
        result[signal+"_delta"]=vals[-1]-vals[0]
        if not all(math.isfinite(result[signal+k]) for k in ("_latest","_mean","_delta")):
            return unavailable("nonfinite_derived_feature")
    return {"status":"features_only_no_validated_model","reason":None,"features":result,
            "probability":None,"remaining_horizon_s":int(1800-elapsed)}
