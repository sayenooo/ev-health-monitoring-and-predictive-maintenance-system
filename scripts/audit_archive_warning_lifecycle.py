"""Verify warning playback against the artifacts of a passed archive scenario."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from healthcar.warning_replay import WarningTracker


def load_streams(root):
    receipt_bytes = (root / "summary.json").read_bytes()
    receipt = json.loads(receipt_bytes)
    if (receipt["schema_version"] != "healthcar.source_scenario_result.v1"
            or receipt["status"] != "passed" or receipt["do_not_consume"] is not False):
        raise ValueError("Expected a passed, consumable archive replay")
    streams = {}
    for source in receipt["sources"]:
        for name, digest in source["streams"].items():
            parts = (source["id"], name)
            if any(Path(part).name != part or part in (".", "..") for part in parts):
                raise ValueError(f"Invalid stream path: {parts}")
            stream_id = "/".join(parts)
            raw = (root / stream_id).read_bytes()
            if sha256(raw).hexdigest() != digest or stream_id in streams:
                raise ValueError(f"Stream integrity check failed: {stream_id}")
            streams[stream_id] = [json.loads(line) for line in raw.splitlines()]
    if not streams:
        raise ValueError("Replay has no streams")
    return streams, sha256(receipt_bytes).hexdigest()


def replay(streams, mode):
    tracker = WarningTracker(mode)
    return {
        name: [tracker.accept(row) for row in rows]
        for name, rows in streams
    }, tracker.counts


def audit(root):
    streams, receipt_hash = load_streams(root)
    items = list(streams.items())
    results = {}
    for mode in ("sparse", "illustrative_contiguous"):
        outputs, counts = replay(streams.items(), mode)
        reversed_outputs, reversed_counts = replay(reversed(items), mode)
        if outputs != reversed_outputs or counts != reversed_counts:
            raise ValueError(f"{mode} depends on source traversal order")

        transitions_by_component = {}
        for name, events in outputs.items():
            for raw, event in zip(streams[name], events, strict=True):
                decision = raw["decision"]
                if (event["recommendation"] != decision["recommendation"]
                        or event["original_review"] != decision["review"]
                        or event["original_notification"] != decision["notification"]
                        or event["unavailable_reason"] != raw["unavailable_reason"]
                        or event["physical_failure_probability"] is not None):
                    raise ValueError(f"Original result changed in {name}")
                if mode == "sparse" and (event["episode"] is not None or event["open"] is not None):
                    raise ValueError(f"Sparse playback inferred an episode in {name}")
                component = event["identity"]["component"]
                transitions_by_component.setdefault(component, Counter())[event["transition"]] += 1
        results[mode] = {"counts": dict(counts), "transitions_by_component": transitions_by_component}

    lifecycle = results["illustrative_contiguous"]["counts"]
    if not all(lifecycle.get(step) for step in ("review_opened", "review_continues", "review_closed")):
        raise ValueError("Archive streams do not exercise opening, continuing and closing")
    return {
        "status": "passed",
        "source_receipt_sha256": receipt_hash,
        "streams_hash_verified": len(streams),
        "reverse_source_order_matches": True,
        "results": results,
        "scope": "Archive-backed model outputs; grouping and closing are illustrative engineering rules.",
        "full_g6_acceptance": False,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("replay_dir", type=Path, help="Directory containing the archive replay summary")
    args = parser.parse_args()
    print(json.dumps(audit(args.replay_dir), indent=2, sort_keys=True))
