"""Public source structural audit only, no fault label contents or model fitting."""
import argparse
import collections
import hashlib
import http.cookiejar
import io
import json
from pathlib import Path, PurePosixPath
import re
import tempfile
import urllib.request
import zipfile

import pyarrow as pa
import rarfile

from probe_public_battery_fault_sources import SHARE, UA

TUM_SIZE=305568300
TUM_SHA="e9feeaa31e73d85aa7a9f4bda204f7739f6ff08f033c212c7d0b5632dde9dbdc"
LI_SIZE=20779637
LI_MD5="33d92788aa81eb78b5184a106140ad02"
LI_URL="https://zenodo.org/records/23980122/files/Data%20%26%20Code.rar?download=1"

def download(opener,url,path,size,expected,algorithm,*,dynamic_container=False):
    h=hashlib.new(algorithm);sha=hashlib.sha256();n=0
    with opener.open(urllib.request.Request(url,headers=UA),timeout=120) as src,path.open("xb") as out:
        while True:
            block=src.read(1024*1024)
            if not block:break
            n+=len(block)
            if n>(400*1024*1024 if dynamic_container else size):raise ValueError("publisher size exceeded")
            h.update(block);sha.update(block);out.write(block)
    match=n==size and h.hexdigest()==expected
    if not match and not dynamic_container:raise ValueError("frozen source identity mismatch")
    return dict(bytes=n,sha256=sha.hexdigest(),expected_digest_algorithm=algorithm,expected_digest=expected,container_matches_prior=match)

def tum(path):
    opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    with opener.open(urllib.request.Request(SHARE,headers=UA),timeout=60) as src:
        if len(src.read(2*1024*1024+1))>2*1024*1024:raise ValueError("landing page budget")
    pin=download(opener,SHARE+"/download",path,TUM_SIZE,TUM_SHA,"sha256",dynamic_container=True)
    with zipfile.ZipFile(path) as z:
        members=[m for m in z.infolist() if not m.is_dir()]
        if len(members)!=30 or sum(m.file_size for m in members)>4*1024**3:raise ValueError("archive inventory drift")
        names={m.filename for m in members}
        if len(names)!=30:raise ValueError("duplicate archive names")
        manifest="m1765567/checksums.sha512"
        if z.getinfo(manifest).file_size>100000:raise ValueError("manifest budget")
        expected={}
        for line in z.read(manifest).decode("utf-8-sig").splitlines():
            if not line.strip():continue
            m=re.fullmatch(r"([0-9a-fA-F]{128})\s+\*?(.+)",line.strip())
            if not m:raise ValueError("checksum manifest format")
            raw=m.group(2).replace("\\", "/").removeprefix("./")
            q=PurePosixPath(raw)
            if q.is_absolute() or ".." in q.parts or re.match(r"^[A-Za-z]:",raw):raise ValueError("unsafe manifest member")
            p=raw if raw in names else "m1765567/"+raw
            if p not in names or p in expected:raise ValueError("manifest member mismatch")
            expected[p]=m.group(1).lower()
        if set(expected)!=names-{manifest}:raise ValueError("manifest coverage mismatch")
        profiles=[]
        for m in members:
            if m.filename==manifest:continue
            h=hashlib.sha512()
            with z.open(m) as f:
                for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
            if h.hexdigest()!=expected[m.filename]:raise ValueError("member SHA512 mismatch")
            if not m.filename.endswith(".feather"):continue
            if m.file_size>512*1024**2:raise ValueError("individual Feather size budget")
            with pa.ipc.open_file(pa.BufferReader(z.read(m))) as reader:
                columns=reader.schema.names
                # Only schema and row counts. No value statistics or outcome labels.
                n=sum(reader.get_batch(i).num_rows for i in range(reader.num_record_batches))
            cells=sum(bool(re.fullmatch(r"cell_voltage_\d+",c,re.I)) for c in columns)
            temps=sum(bool(re.search(r"temp",c,re.I)) for c in columns)
            profiles.append(dict(record_kind="laboratory" if "/cell/" in m.filename.lower() else "vehicle",
                 defect_named="cell_defect" in m.filename.lower(),rows=n,columns=len(columns),
                 pack_voltage_U="U" in columns,pack_current_I="I" in columns,soc="SOC" in columns,
                 cell_voltage_columns=cells,temperature_named_columns=temps,
                 elapsed_time_s="time_s" in columns,calendar_date="date" in columns))
        return dict(status="MEMBER_CHECKSUM_AND_SCHEMA_VERIFIED",**pin,member_sha512_matches=len(expected),manifest_sha256=hashlib.sha256(z.read(manifest)).hexdigest(),member_digest_set_sha256=hashlib.sha256(json.dumps(expected,sort_keys=True).encode()).hexdigest(),profiles=profiles,prior_container_identity_verified=pin["container_matches_prior"],
                    physical_identity_verified=False,outcome_event_time_verified=False)
def li(path):
    pin=download(urllib.request.build_opener(),LI_URL,path,LI_SIZE,LI_MD5,"md5")
    with rarfile.RarFile(path) as z:
        files=[m for m in z.infolist() if not m.isdir()]
        if len(files)>10000 or len({m.filename for m in files})!=len(files):raise ValueError("RAR inventory drift")
        data=set();labels=set()
        for m in files:
            p=PurePosixPath(m.filename)
            if p.is_absolute() or ".." in p.parts:raise ValueError("unsafe member")
            if p.parent.name in ("Data","Label") and re.fullmatch(r"\d+\.csv",p.name):
                (data if p.parent.name=="Data" else labels).add(int(p.stem))
        return dict(status="ARCHIVE_HEADER_VERIFIED",**pin,members=len(files),data_members=len(data),label_members=len(labels),
                    matching_snapshot_ids=(data==labels),contiguous_zero_based=(data==set(range(len(data)))),
                    label_contents_read=False,vehicle_groups_verified=False)
def main(output):
    sources={}
    with tempfile.TemporaryDirectory(prefix="public-battery-audit-") as tmp:
        for name,fn,suffix in (("bilfinger2025",tum,"zip"),("li2026_evfault",li,"rar")):
            try:sources[name]=fn(Path(tmp)/("source."+suffix))
            except Exception as e:sources[name]=dict(status="BLOCKED",error_type=type(e).__name__,reason=str(e))
    z=dict(status="PUBLIC_BATTERY_PAYLOAD_AUDIT",sources=sources,models_scored=False,labels_opened=False,independent_cohort_admitted=False)
    with output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
    if any(v["status"]=="BLOCKED" for v in sources.values()):raise SystemExit(2)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);main(p.parse_args().output)
