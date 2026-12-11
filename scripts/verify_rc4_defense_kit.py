"""Verify the selected defense kit against frozen RC4 pins before safe extraction."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile

RC4="255e71f1c5a6f496adb387e33d8495c25c266bb7"
PINS={
    "docs/HealthCar_BDAPP_Defense_Final_20261211.pptx": "2b196d1c5458863662154b776b84e79e7d489ee6",
    "docs/BDAPP_FINAL_RESEARCH_REPORT_20261201.md": "e54e38383e8b078b1e302fa1eb9b6434ef0c3377",
    "docs/BDAPP_DEFENSE_REHEARSAL_SCRIPT_20261211.md": "65efef3a23c3fc8c110c2b458ce3d1487bfd243c",
    "docs/BDAPP_DEFENSE_RESEARCH_ADDENDUM_20261212.md": "266b2c3a2a2a5254451437386d2e4e1a1e4f858b",
    "docs/BDAPP_FINAL_RUN_GUIDE_20261210.md": "daa7b0172ecd989d8d4094b9eaa5f7c03506772a",
    "docs/BDAPP_P01_LI_V3_ROBUST_CALIBRATION_RESULTS_20261212.md": "312c6cfba254864ed7e72f3a290958fd00ab69d1",
    "reports/defense_public_recheck_20261212.md": "7e99b3e85fce9ea765e65cb8468178f5c3400c53",
    "reports/defense_candidate_source_kit_replay_20261212.md": "b974c75852bb0403ad199bc7f2870983f2c06f36",
    "demo/bdapp/index.html": "c096878836f7b0c9a5adea49783e07fd6c8240a1",
    "demo/bdapp/journal.html": "657e4b799d5066d14e9f96f203794f3586ebfa1d",
    "demo/bdapp/verified_sparse_replay.json": "17c9f33c038f1fe04ea803fe2239e6533e08ad43"
}
NOTES={
    "docs/BDAPP_DEFENSE_DAY_RUNBOOK_20261212.md",
    "docs/BDAPP_FIVE_COMPONENT_DEFENSE_STATUS_20261212.md",
    "docs/BDAPP_DEFENSE_RESEARCH_ADDENDUM_20261212.md",
    "reports/defense_final_navigation_audit_20261212.md",
}
MAX_BYTES=20*1024*1024
def require(ok,msg):
    if not ok:raise ValueError(msg)
def pairs(items):
    d={}
    for k,v in items:
        require(k not in d,"duplicate JSON key")
        d[k]=v
    return d
def blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def verify(path,expected_sha256=None):
    require(path.stat().st_size<=MAX_BYTES,"archive size")
    raw=path.read_bytes()
    digest=hashlib.sha256(raw).hexdigest()
    if expected_sha256 is not None:require(digest==expected_sha256,"archive digest")
    expected={"RC4/"+p for p in PINS}|{"later-notes/"+p for p in NOTES}
    with ZipFile(path) as z:
        infos=z.infolist()
        require(len(infos)==len(expected)+2 and set(z.namelist())==expected|{"START-HERE.txt","MANIFEST.json"},"member inventory")
        require(sum(i.file_size for i in infos)<=MAX_BYTES and all(not i.is_dir() for i in infos),"expanded size")
        payload={i.filename:z.read(i) for i in infos}
    m=json.loads(payload["MANIFEST.json"],object_pairs_hook=pairs)
    require(m["schema"]=="healthcar.defense-kit.v1" and m["pinned_revision"]==RC4 and m["independent_field_validation"] is False,"manifest scope")
    notes_rev=m["notes_revision"]
    require(isinstance(notes_rev,str) and re.fullmatch("[0-9a-f]{40}",notes_rev),"notes revision")
    entries=m["files"]
    require(len(entries)==len(expected) and {e["path"] for e in entries}==expected,"manifest inventory")
    for e in entries:
        name=e["path"];b=payload[name]
        require(e["bytes"]==len(b) and e["sha256"]==hashlib.sha256(b).hexdigest() and e["git_blob_sha1"]==blob(b),"member digest: "+name)
        if name.startswith("RC4/"):
            require(e["source_revision"]==RC4 and blob(b)==PINS[name[4:]],"frozen pin: "+name)
        else:require(e["source_revision"]==notes_rev,"notes revision")
    return payload,dict(status="PASS_SCOPED",archive_sha256=digest,archive_bytes=len(raw),frozen_files=len(PINS),later_note_files=len(NOTES),notes_revision=notes_rev,notes_authenticated=False,independent_field_validation=False)
def extract_verified(payload,destination):
    destination.mkdir(parents=True,exist_ok=False)
    for name,b in payload.items():
        p=destination/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(b)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path)
    p.add_argument("--expected-sha256")
    p.add_argument("--extract",type=Path)
    a=p.parse_args()
    payload,receipt=verify(a.archive,a.expected_sha256)
    if a.extract:extract_verified(payload,a.extract)
    print(json.dumps(receipt,indent=2))
if __name__=="__main__":main()
