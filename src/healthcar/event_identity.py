"""Versioned event roles for saved-result playback; original v1 bytes unchanged."""
from datetime import datetime
from healthcar.component_results import adapt_result, ResultInputError

RESULT_V2 = 'healthcar.component_result.v2'
REPLAY_V2 = 'healthcar.saved_replay.v2'
THERMAL = 'coolant_inlet_temperature_monitoring'


def adapt_role_aware(event):
    result = adapt_result(event)
    role = 'result'
    if result['task'] == THERMAL:
        if result['status'] == 'available':
            issue = event.get('forecast_issued_at')
            if (issue is None or event.get('expected_snapshot_at') != event['as_of']
                    or datetime.fromisoformat(issue) >= datetime.fromisoformat(event['as_of'])):
                raise ResultInputError('thermal assessment requires a prior issue and current target')
            role = 'monitoring_assessment'
        else:
            if 'forecast_issued_at' in event or 'expected_snapshot_at' in event:
                raise ResultInputError('ambiguous thermal input quality event')
            role = 'input_quality'
    result.update(schema_version=RESULT_V2, event_role=role)
    return result


def ordered_clock(result):
    """Strict source clock with a single documented same-time exception.

    A thermal assessment precedes an input-quality event at the same stamp.
    Duplicate roles, reversed pairs and reversed timestamps remain invalid.
    """
    stamp = result['timing']['as_of']
    if stamp is None:
        raise ResultInputError('unknown assessment time')
    clock = datetime.fromisoformat(stamp) if isinstance(stamp, str) else stamp
    if result.get('schema_version') != RESULT_V2:
        if 'event_role' in result:
            raise ResultInputError('event role requires v2 schema')
        return clock, 0
    role = result.get('event_role')
    expected = ('monitoring_assessment' if result['status'] == 'available' else 'input_quality') if result['task'] == THERMAL else 'result'
    if role != expected:
        raise ResultInputError('unexpected event role')
    return clock, int(role == 'input_quality')
