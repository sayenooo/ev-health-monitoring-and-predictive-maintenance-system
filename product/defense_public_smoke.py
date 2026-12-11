"""Public deployment smoke, bounded to synthetic/stateless requests."""
import hashlib
import json

from public_smoke import request, run


def main():
    cockpit = request("/cockpit")
    markers = ("tour-start", "tour-panel", "tour-next", "tour-back", "tour-exit", "cockpit-alert-order")
    for marker in markers:
        assert ('id="' + marker + '"').encode() in cockpit, marker
    for value in ("workflow", "newest", "selected_first"):
        assert ('value="' + value + '"').encode() in cockpit, value
    assert b"Engineering console styling" in cockpit
    assert b'HealthCarCockpitAlerts' in request("/cockpit_alerts.js")
    run("3.9.0", live=False)
    print(json.dumps({
        "public_defense_features": "PASS",
        "cockpit_markers": list(markers),
        "alert_orderings": ["workflow", "newest", "selected_first"],
        "cockpit_response_sha256": hashlib.sha256(cockpit).hexdigest(),
        "scope": "HTTP presence and stateless API smoke; not public browser interaction or field validation"
    }, sort_keys=True))


if __name__ == "__main__":
    main()
