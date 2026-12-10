"""One-command pinned archive verification followed by durable journal audit.

The bridge copies verified source outputs, not synthetic model outputs.
The derived source receipt explicitly records its parent workflow digest.
"""
import argparse
import json
from pathlib import Path
import shutil

import audit_unified_episode_journals as unified
import audit_bmw_episode_journal as bmw
import audit_regular_grid_episode_journal as regular
import audit_sparse_episode_history as sparse
from verify_combined_pinned_runtime import verify, digest, ROOT, NASA_HASHES, CHARGING_HASH


def bridge(workflow_dir, destination, reference=unified.REFERENCE):
    root, out, reference = map(lambda p: Path(p).resolve(), (workflow_dir,destination,reference))
    if root==out or root in out.parents or out in root.parents:
        raise ValueError("bridge requires a separate destination")
    receipt_path=root/"workflows.json"
    receipt=json.loads(receipt_path.read_bytes())
    refs=json.loads(reference.read_bytes())["streams"]
    if (receipt.get("status")!="passed" or receipt.get("full_g5_acceptance") is not False
            or receipt.get("full_g6_acceptance") is not False or receipt.get("independent_ev_validation") is not False
            or receipt["source"]["matched_streams"]!=18 or set(refs)!=unified.EXPECTED
            or set(receipt["source"]["streams"])!=set(refs)
            or receipt["source"]["totals"]!=dict(records=10957,available=10729,unavailable=228,reviews=80,notifications=4)
            or receipt["nasa"]["hashes"]!=NASA_HASHES or receipt["nasa"]["policy_rows"]!=7136
            or receipt["charging"]["total_records"]!=560329
            or receipt["charging"]["combined_runtime_sha256"]!=CHARGING_HASH):
        raise ValueError("completed pinned workflow receipt required")
    registry=json.loads((ROOT/"components/research_packages.json").read_text())["packages"]
    if receipt["archives"]!={k:v["sha256"] for k,v in registry.items()}:
        raise ValueError("archive inventory mismatch")
    parent_hash=digest(receipt_path)
    plans=[]
    for name in sorted(refs):
        if name in bmw.TRIPS:
            adapter,filename="battery_electrical",bmw.FILENAME
        elif name in regular.CONFIG:
            adapter,filename=name,regular.CONFIG[name][0]
        else:
            adapter,filename=sparse.CONFIG[name][:2]
        source_dir=root/"source"/name/"output"
        path=source_dir/filename
        summary=source_dir/"summary.json"
        if not path.resolve().is_relative_to(root) or not summary.resolve().is_relative_to(root):
            raise ValueError("unsafe parent path")
        child=json.loads(summary.read_bytes())
        if (set(p.name for p in source_dir.glob("*.jsonl"))!={filename}
                or child.get("status")!="passed" or digest(path)!=refs[name]
                or receipt["source"]["streams"][name]["sha256"]!=refs[name]):
            raise ValueError("parent source output mismatch: "+name)
        plans.append((name,adapter,filename,path,summary,child))
    out.mkdir(exist_ok=False)
    sources=[]
    for name,adapter,filename,path,summary,child in plans:
        target=out/name
        target.mkdir()
        shutil.copyfile(path,target/filename)
        shutil.copyfile(summary,target/"summary.json")
        if digest(target/filename)!=refs[name] or digest(path)!=refs[name] or digest(summary)!=digest(target/"summary.json"):
            raise ValueError("bridge copy mismatch")
        sources.append(dict(id=name,adapter=adapter,streams={filename:refs[name]},
                            receipt_sha256=digest(target/"summary.json"),receipt=child))
    if digest(receipt_path)!=parent_hash:
        raise ValueError("parent receipt changed")
    report=dict(schema_version="healthcar.source_scenario_result.v1",status="passed",do_not_consume=False,
                provenance="derived from completed pinned combined workflow; byte-preserving bridge, not a new inference run",
                parent_workflow_sha256=parent_hash,sources=sources,g5_full_acceptance=False,independent_ev_validation=False)
    partial=out/"summary.json.partial"
    partial.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    partial.replace(out/"summary.json")
    return report


def run(packages,output,workers=4):
    packages,output=Path(packages).resolve(),Path(output).resolve()
    if (not packages.is_dir() or output.exists() or output.is_relative_to(packages)
            or packages.is_relative_to(output) or output.is_relative_to(ROOT)):
        raise ValueError("original packages directory and fresh external output required")
    if type(workers) is not int or not 1<=workers<=4:
        raise ValueError("workers must be 1..4")
    output.mkdir(parents=True,exist_ok=False)
    reference=unified.REFERENCE
    workflow=output/"workflow"
    verify(packages,workflow,reference,workers)
    bridge(workflow,output/"source_bridge",reference)
    result=unified.audit(output/"source_bridge",output/"journals",reference)
    if result["status"]!="passed" or result["totals"]!=unified.PINNED or result["journals"]!=22:
        raise ValueError("unified journal acceptance mismatch")
    report=dict(schema_version="healthcar.final_research_run.v1",status="passed",do_not_consume=False,
                workflow_sha256=digest(workflow/"workflows.json"),
                bridge_sha256=digest(output/"source_bridge/summary.json"),
                journal_sha256=digest(output/"journals/summary.json"),
                journal_receipt="journals/summary.json",source_streams=18,journals=22,
                full_g5_acceptance=False,full_g6_acceptance=False,independent_ev_validation=False)
    partial=output/"summary.json.partial"
    partial.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    partial.replace(output/"summary.json")
    return report


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--packages-dir",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    p.add_argument("--workers",type=int,default=4)
    a=p.parse_args()
    print(json.dumps(run(a.packages_dir,a.output_dir,a.workers),indent=2))
