"""Public deployment smoke, bounded to synthetic/stateless requests."""
import hashlib
import json
import os

from public_smoke import request, run


def main():
    initial = request("/api/health")
    assert initial["status"] == "ok" and initial["version"] == "3.9.0", initial
    cockpit = request("/cockpit")
    markers = ("tour-start", "tour-panel", "tour-next", "tour-back", "tour-exit", "cockpit-alert-order")
    for marker in markers:
        assert ('id="' + marker + '"').encode() in cockpit, marker
    for value in ("workflow", "newest", "selected_first"):
        assert ('value="' + value + '"').encode() in cockpit, value
    assert b"Engineering console styling" in cockpit
    assert b'HealthCarCockpitAlerts' in request("/cockpit_alerts.js")
    run("3.9.0", live=False)
    final = request("/api/health")
    assert final["status"] == "ok" and final["version"] == initial["version"], final
    print(json.dumps({
        "public_defense_features": "PASS",
        "test_revision": os.environ.get("GITHUB_SHA"),
        "version_before": initial["version"],
        "version_after": final["version"],
        "cockpit_markers": list(markers),
        "alert_orderings": ["workflow", "newest", "selected_first"],
        "cockpit_response_sha256": hashlib.sha256(cockpit).hexdigest(),
        "scope": "HTTP presence and stateless API smoke; not public browser interaction or field validation"
    }, sort_keys=True))


if __name__ == "__main__":
    main()
