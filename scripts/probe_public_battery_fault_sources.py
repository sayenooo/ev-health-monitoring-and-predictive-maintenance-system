"""Aggregate-only publisher acquisition probe. Never reads labels or runs external code."""
import argparse
import collections
import hashlib
import http.cookiejar
import json
from pathlib import Path, PurePosixPath
import tempfile
import urllib.request
import zipfile

UA={"User-Agent":"HealthCar academic source audit","Accept-Encoding":"identity"}
LI="https://zenodo.org/api/records/23980122"
SHARE="https://dataserv.ub.tum.de/index.php/s/m1765567"
LIMIT=400*1024*1024
def li():
    with urllib.request.urlopen(urllib.request.Request(LI,headers=UA),timeout=60) as s:
        raw=s.read(4*1024*1024+1)
    if len(raw)>4*1024*1024:raise ValueError("metadata budget")
    z=json.loads(raw)
    if str(z["id"])!="23980122":raise ValueError("record mismatch")
    return dict(status="METADATA_VERIFIED",doi=z.get("doi"),access=z["metadata"].get("access_right"),
                license=z["metadata"].get("license"),files=[dict(name=f["key"],bytes=f["size"],checksum=f["checksum"]) for f in z.get("files",[])],payload_read=False)
def tum():
    # Ordinary anonymous public-share session cookies; stop if server requires credentials.
    opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    with opener.open(urllib.request.Request(SHARE,headers=UA),timeout=60) as s:
        page=s.read(2*1024*1024+1)
    if len(page)>2*1024*1024:raise ValueError("landing page budget")
    if b'password-protected' in page.lower():raise ValueError("public access not established")
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"source.zip";h=hashlib.sha256();n=0
        with opener.open(urllib.request.Request(SHARE+"/download",headers=UA),timeout=120) as s,p.open("xb") as f:
            first=s.read(4)
            if first!=b"PK\x03\x04":raise ValueError("share did not deliver ZIP; no bypass attempted")
            f.write(first);h.update(first);n=4
            while True:
                block=s.read(1024*1024)
                if not block:break
                n+=len(block)
                if n>LIMIT:raise ValueError("download budget exceeded")
                h.update(block);f.write(block)
        if n<100*1024*1024:raise ValueError("unexpected small archive")
        with zipfile.ZipFile(p) as z:
            members=[m for m in z.infolist() if not m.is_dir()]
            if len(members)>10000 or sum(m.file_size for m in members)>4*1024**3:raise ValueError("archive expansion budget")
            if len({m.filename for m in members})!=len(members):raise ValueError("duplicate member")
            for m in members:
                q=PurePosixPath(m.filename)
                if q.is_absolute() or ".." in q.parts or "\\" in m.filename:raise ValueError("unsafe member")
            counts=collections.Counter(PurePosixPath(m.filename).suffix.lower() or "(none)" for m in members)
            defect_named=sum("cell_defect" in m.filename.lower() for m in members)
        return dict(status="ZIP_INVENTORY_VERIFIED",bytes=n,sha256=h.hexdigest(),file_count=len(members),extensions=dict(counts),
                    defect_named_members=defect_named,source_checksum_match=None,member_contents_read=False)
def run(output):
    sources={}
    for name,fn in (("li2026_evfault",li),("bilfinger2025",tum)):
        try:sources[name]=fn()
        except Exception as e:sources[name]=dict(status="BLOCKED",error_type=type(e).__name__,reason=str(e))
    z=dict(status="PUBLIC_BATTERY_SOURCE_PROBE",sources=sources,labels_opened=False,model_scored=False,independent_cohort_admitted=False)
    with output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
    if any(v["status"]=="BLOCKED" for v in sources.values()):raise SystemExit(2)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
