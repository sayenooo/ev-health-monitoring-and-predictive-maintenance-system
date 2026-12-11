"""Local original-archive runner with clean-checkout and revision-bound receipt.
No data upload; output stays outside the repository.
"""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def git(root,*args):
    return subprocess.check_output(["git","-C",str(root),*args],text=True).strip()

def revision(root):
    head=git(root,"rev-parse","HEAD")
    if git(root,"status","--porcelain","--untracked-files=all"):
        raise ValueError("clean Git checkout required")
    return dict(commit=head,tree=git(root,"rev-parse","HEAD^{tree}"))

def archives(root,packages):
    pins=json.loads((root/"components/research_packages.json").read_text())["packages"]
    if set(pins)!={"battery","motor","inverter","thermal","charging"}:raise ValueError("unexpected package registry")
    actual={}
    for k,v in pins.items():
        p=packages/v["file"]
        if not p.is_file() or p.is_symlink():raise ValueError("original archive unavailable: "+k)
        h=sha(p)
        if h!=v["sha256"]:raise ValueError("original archive hash mismatch: "+k)
        actual[k]=h
    return actual

def inspect_receipt(out):
    p=out/"summary.json"
    z=json.loads(p.read_text())
    if (z.get("schema_version")!="healthcar.final_research_run.v1" or z.get("status")!="passed"
        or z.get("do_not_consume") is not False or z.get("source_streams")!=18 or z.get("journals")!=22
        or any(z.get(k) is not False for k in ("full_g5_acceptance","full_g6_acceptance","independent_ev_validation"))):
        raise ValueError("final receipt scope mismatch")
    paths={"workflow_sha256":"workflow/workflows.json","bridge_sha256":"source_bridge/summary.json","journal_sha256":"journals/summary.json"}
    for k,rel in paths.items():
        if sha(out/rel)!=z[k]:raise ValueError("child receipt hash mismatch: "+k)
    return dict(final_receipt_sha256=sha(p),child_receipt_hashes={k:z[k] for k in paths},source_streams=18,journals=22)

def run(packages,output,workers):
    root=ROOT.resolve();packages=packages.resolve();output=output.resolve()
    if output.exists() or output.is_relative_to(root) or output.is_relative_to(packages) or packages.is_relative_to(output):
        raise ValueError("fresh external output directory required")
    if type(workers) is not int or not 1<=workers<=4:raise ValueError("workers must be 1..4")
    before=revision(root);hashes=archives(root,packages)
    start=time.monotonic()
    subprocess.run([sys.executable,str(root/"scripts/run_healthcar_final.py"),"--packages-dir",str(packages),"--output-dir",str(output),"--workers",str(workers)],cwd=root,check=True)
    result=inspect_receipt(output)
    if revision(root)!=before or archives(root,packages)!=hashes:raise ValueError("revision or source changed during run")
    versions={}
    for k in ("numpy","pandas","scipy","scikit-learn","pyarrow","joblib"):
        try:versions[k]=importlib.metadata.version(k)
        except importlib.metadata.PackageNotFoundError:versions[k]=None
    z=dict(status="passed",scope="clean_revision_bound_original_archive_replay",**before,archives=hashes,**result,
           python=platform.python_version(),system=platform.system(),dependencies=versions,workers=workers,seconds=time.monotonic()-start,
           full_g5_acceptance=False,full_g6_acceptance=False,independent_ev_validation=False)
    dest=output/"revision_attestation.json";tmp=dest.with_suffix(".json.partial")
    if dest.exists():raise ValueError("attestation already exists")
    with tmp.open("x") as f:json.dump(z,f,indent=2,allow_nan=False);f.write("\n")
    tmp.rename(dest)
    return z
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--packages-dir",type=Path,required=True);p.add_argument("--output-dir",type=Path,required=True);p.add_argument("--workers",type=int,default=4)
    a=p.parse_args();print(json.dumps(run(a.packages_dir,a.output_dir,a.workers),indent=2))
