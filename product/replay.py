"""Read-only playback of the repository's pinned representative source results."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "examples" / "research_replay"
EXPECTED = {"battery_01","battery_02","charging_03","charging_04","charging_05",
            "inverter_06","motor_07","motor_08","thermal_09","thermal_10"}
class ReplayUnavailable(RuntimeError):
    pass

def check(condition):
    if not condition:
        raise ValueError("Invalid archive")

def load_replay(root=ROOT):
    try:
        manifest = json.loads((root/"scenario.json").read_text(encoding="utf-8"))
        provenance = json.loads((root/"provenance.json").read_text(encoding="utf-8"))
        check(manifest["schema_version"] == "healthcar.saved_replay.v1" and manifest["mode"] == "saved_result_playback")
        definitions = manifest["streams"]
        check(len(definitions)==10 and {s["id"] for s in definitions}==EXPECTED)
        prov = {s["stream"]:s["original_rows"] for s in provenance["streams"]}
        check(len(provenance["streams"])==10 and set(prov)==EXPECTED)
        streams=[]
        for s in definitions:
            sid=s["id"]
            check(s["path"]==sid+".jsonl")
            raw=(root/s["path"]).read_bytes()
            check(hashlib.sha256(raw).hexdigest()==s["sha256"])
            events=[json.loads(line) for line in raw.decode("utf-8").splitlines()]
            check(len(events)==len(prov[sid]) and len(events)>0)
            rows=[]
            for event, origin in zip(events,prov[sid]):
                check(all(event.get(k)==v for k,v in s["identity"].items()))
                check(event["time_basis"]==s["time_basis"] and event["task"] in s["tasks"])
                check(type(event["review"]) is bool and type(event["notification"]) is bool)
                probability=event.get("fault_probability")
                if probability is not None:
                    check(event["task"]=="session_technical_termination_risk"
                          and event.get("probability_definition")=="reported technical session termination within 30 min, not physical component failure"
                          and type(probability) in (int,float) and 0<=probability<=1
                          and probability==event.get("estimate"))
                check(type(origin["line_number"]) is int and origin["line_number"]>0)
                check(re.fullmatch(r"[A-Za-z0-9_.-]+\.jsonl",origin["source_file"]) is not None)
                rows.append({"event":event,"origin":origin})
            streams.append({"id":sid,"sha256":s["sha256"],"identity":s["identity"],
                            "time_basis":s["time_basis"],"rows":rows})
        records=[r["event"] for s in streams for r in s["rows"]]
        check(len(records)==15)
        # Counts follow the existing archive availability contract (estimate is present).
        summary={"streams":len(streams),"records":len(records),
                 "available":sum(r.get("estimate") is not None for r in records),
                 "unavailable":sum(r.get("estimate") is None for r in records),
                 "review_flags":sum(r["review"] for r in records),
                 "notifications":sum(r["notification"] for r in records)}
        result={"mode":"saved_result_playback","scope":"Sparse representative archived results; separate assets and clocks",
                "manifest_sha256":hashlib.sha256((root/"scenario.json").read_bytes()).hexdigest(),
                "stream_hashes_verified_against_manifest":True,"original_archives_reattested":False,
                "new_inference":False,"field_validated":False,"summary":summary,"streams":streams}
        json.dumps(result,allow_nan=False)
        return result
    except (OSError,ValueError,KeyError,TypeError,AttributeError,OverflowError) as e:
        raise ReplayUnavailable("Replay unavailable") from e
