"""Reconcile all 18 pinned source streams with 22 durable SQLite histories."""
import argparse
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import sqlite3

import audit_bmw_episode_journal as bmw
import audit_regular_grid_episode_journal as regular
import audit_sparse_episode_history as sparse
from healthcar.episode_journal import _canonical

REFERENCE = bmw.REFERENCE
EXPECTED = set(bmw.TRIPS) | set(regular.CONFIG) | set(sparse.CONFIG)
PINNED = dict(records=10957, unavailable=228, original_reviews=80, original_notifications=4)


def totals(rows):
    return dict(records=len(rows), unavailable=sum(r["status"]=="unavailable" for r in rows),
                original_reviews=sum(r["decision"]["review"] for r in rows),
                original_notifications=sum(r["decision"]["notification"] for r in rows))


def preflight(root, reference):
    receipt_raw = (root/"summary.json").read_bytes()
    receipt = json.loads(receipt_raw)
    if (receipt.get("schema_version") != "healthcar.source_scenario_result.v1"
            or receipt.get("status") != "passed" or receipt.get("do_not_consume") is not False):
        raise ValueError("passed source scenario required")
    ref_raw = reference.read_bytes()
    refs = json.loads(ref_raw)["streams"]
    sources = receipt["sources"]
    if len(sources)!=18 or {s["id"] for s in sources}!=EXPECTED or set(refs)!=EXPECTED:
        raise ValueError("18-stream inventory mismatch")
    counts, inputs = {}, {}
    for s in sources:
        name=s["id"]
        filename=(bmw.FILENAME if name in bmw.TRIPS else
                  regular.CONFIG[name][0] if name in regular.CONFIG else sparse.CONFIG[name][1])
        if s["streams"] != {filename:refs[name]}:
            raise ValueError("stream declaration mismatch")
        path=(root/name/filename).resolve()
        if not path.is_relative_to(root):
            raise ValueError("unsafe input path")
        raw=path.read_bytes()
        if bmw.digest(raw)!=refs[name]:
            raise ValueError("pinned stream hash mismatch: "+name)
        rows=[json.loads(line) for line in raw.splitlines()]
        if not rows:
            raise ValueError("empty source")
        counts[name]=totals(rows)
        inputs[name]=Counter(_canonical(r) for r in rows)
    return bmw.digest(receipt_raw),bmw.digest(ref_raw),counts,inputs,refs


def read_db(path, table):
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        if db.execute("PRAGMA integrity_check").fetchall()!=[("ok",)]:
            raise ValueError("SQLite integrity check failed")
        return [(json.loads(raw),json.loads(out)) for raw,out in
                db.execute("SELECT input,output FROM "+table+" ORDER BY seq")]


def audit(replay_dir,output_dir,reference=REFERENCE):
    root,out,reference=Path(replay_dir).resolve(),Path(output_dir).resolve(),Path(reference).resolve()
    if root==out or root in out.parents or out in root.parents or reference==out or out in reference.parents:
        raise ValueError("separate output directory required")
    original=preflight(root,reference)
    receipt_hash,ref_hash,source_counts,source_inputs,hashes=original
    expected={key:sum(v[key] for v in source_counts.values()) for key in PINNED}
    if reference==REFERENCE.resolve() and expected!=PINNED:
        raise ValueError("historical aggregate totals changed")
    out.mkdir(exist_ok=False)
    stages=[("battery",bmw.audit,"trips","events",8),
            ("regular_grid",regular.audit,"groups","events",6),
            ("sparse",sparse.audit,"sources","sparse_events",8)]
    evidence,counts,inputs,inventory,components={},{},{},[],{}
    for label,run,entry_key,table,n in stages:
        target=out/label
        result=run(root,target,reference)
        if (result.get("status")!="passed" or result["source_receipt_sha256"]!=receipt_hash
                or result["reference_sha256"]!=ref_hash or len(result[entry_key])!=n):
            raise ValueError("sidecar receipt mismatch")
        declared={}
        for e in result[entry_key]:
            name=e["trip"] if label=="battery" else e["component"] if label=="regular_grid" else e["source"]
            filename=f'{name}-{e["task"]}-{e["horizon"]}.sqlite' if label=="regular_grid" else name+".sqlite"
            if filename in declared:
                raise ValueError("duplicate journal declaration")
            declared[filename]=(name,e)
        paths=sorted(target.glob("*.sqlite"))
        if set(declared)!={p.name for p in paths} or len(paths)!=n:
            raise ValueError("database inventory mismatch")
        stage_rows=0
        for path in paths:
            name,e=declared[path.name]
            pairs=read_db(path,table)
            rows=[r for r,_ in pairs]
            events=[v for _,v in pairs]
            if not rows or len(rows)!=e["records"] or bmw.digest(_canonical(events).encode())!=e["journal_sha256"]:
                raise ValueError("stored journal receipt mismatch")
            for r,v in pairs:
                if (v["original_review"]!=r["decision"]["review"]
                        or v["original_notification"]!=r["decision"]["notification"]
                        or v["recommendation"]!=r["decision"]["recommendation"]
                        or v["unavailable_reason"]!=r["unavailable_reason"]
                        or v["physical_failure_probability"] is not None):
                    raise ValueError("original decision mismatch")
            actual=totals(rows)
            if any(actual[k]!=e[k] for k in ("original_reviews","original_notifications")):
                raise ValueError("decision totals mismatch")
            stage_rows+=actual["records"]
            inputs.setdefault(name,Counter()).update(_canonical(r) for r in rows)
            counts.setdefault(name,Counter()).update(actual)
            comp=rows[0]["identity"]["component"]
            components.setdefault(comp,Counter()).update(actual)
            inventory.append(dict(path=str(path.relative_to(out)),source=name,component=comp,
                                  records=len(rows),journal_sha256=e["journal_sha256"]))
        if stage_rows!=result["records"]:
            raise ValueError("sidecar total mismatch")
        evidence[label]=dict(receipt_sha256=bmw.digest((target/"summary.json").read_bytes()),journals=n,records=stage_rows)
    if counts!=source_counts or inputs!=source_inputs or len(inventory)!=22:
        raise ValueError("global record reconciliation mismatch")
    if preflight(root,reference)!=original:
        raise ValueError("source changed during audit")
    summary=dict(schema_version="healthcar.unified_journal_audit.v1",status="passed",do_not_consume=False,
                 scope="18 pinned source streams; 14 regular-grid journals and 8 sparse histories",
                 source_receipt_sha256=receipt_hash,reference_sha256=ref_hash,source_hashes=hashes,
                 source_streams=18,journals=22,totals=expected,components=components,stages=evidence,
                 journal_inventory=inventory,full_g6_acceptance=False,independent_ev_validation=False)
    partial=out/"summary.json.partial"
    partial.write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    partial.replace(out/"summary.json")
    return summary


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("replay_dir",type=Path)
    p.add_argument("output_dir",type=Path)
    a=p.parse_args()
    print(json.dumps(audit(a.replay_dir,a.output_dir),indent=2))
