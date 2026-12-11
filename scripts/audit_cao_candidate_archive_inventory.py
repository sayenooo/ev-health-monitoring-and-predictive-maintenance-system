"""Remote ZIP inventory, no pickle deserialization, labels or vehicle IDs emitted.
Range requests only. Does not attest full archive digest or independence."""
import argparse
import collections
import io
import json
import re
import urllib.request
import zipfile
from pathlib import Path

RECORD="https://zenodo.org/api/records/10656500"
PINS={"GIS.zip":"2b4d5f9d0d045bbe5bb0318ea84f7e7e",
      "QAS_1.zip":"a3d3a182c7c82df26073a53f698148c8",
      "QAS_2.zip":"9183ff01f6cf3e187716ca3a2d7f6b53",
      "QAS_3.zip":"7cb6410cac2c44890eaccd9d594887bf",
      "QAS_4.zip":"d138ef98e2fb77c12afc88a6043e3be8",
      "QAS_5.zip":"f420b38bab7aca514ab834cbfa0010b8"}
UA={"User-Agent":"HealthCar academic provenance audit","Accept-Encoding":"identity"}
class RangeReader(io.RawIOBase):
    def __init__(self,url,size):
        self.url=url;self.size=size;self.pos=0;self.downloaded=0
    def readable(self):return True
    def seekable(self):return True
    def tell(self):return self.pos
    def seek(self,offset,whence=0):
        self.pos=(offset if whence==0 else self.pos+offset if whence==1 else self.size+offset)
        if self.pos<0:raise ValueError("negative position")
        return self.pos
    def read(self,n=-1):
        n=self.size-self.pos if n<0 else min(n,self.size-self.pos)
        if n<=0:return b""
        if n>8*1024*1024 or self.downloaded+n>32*1024*1024:raise ValueError("range budget exceeded")
        start=self.pos;end=start+n-1
        req=urllib.request.Request(self.url,headers={**UA,"Range":f"bytes={start}-{end}"})
        with urllib.request.urlopen(req,timeout=90) as res:
            if res.status!=206 or res.headers.get("Content-Range")!=f"bytes {start}-{end}/{self.size}":
                raise ValueError("publisher range response not exact; no full download fallback")
            data=res.read(n+1)
        if len(data)!=n:raise ValueError("range length mismatch")
        self.pos+=n;self.downloaded+=n;return data
def inventory(name,entry):
    if entry["checksum"]!="md5:"+PINS[name]:raise ValueError("publisher pin changed")
    size=entry["size"];url="https://zenodo.org/records/10656500/files/"+name+"?download=1"
    r=RangeReader(url,size)
    with zipfile.ZipFile(r) as z:
        members=[m for m in z.infolist() if not m.is_dir()]
        if len(members)>100000:raise ValueError("member budget exceeded")
        if len({m.filename for m in members})!=len(members):raise ValueError("duplicate member")
        # Only classify suffix and generic filenames. Do not publish folder or vehicle IDs.
        exts=collections.Counter(Path(m.filename).suffix.lower() or "(none)" for m in members)
        label_names=collections.Counter(Path(m.filename).name.lower() for m in members if Path(m.filename).name.lower() in ("labels.xls","labels.xlsx","name_list.xls","name_list.xlsx"))
        group=collections.defaultdict(set)
        for m in members:
            p=Path(m.filename)
            match=re.search(r"vin[_-]?([123])(?:\.[^.]+)?$",p.name,re.I)
            if match:group[str(p.parent)].add(match.group(1))
        blocks=collections.Counter("".join(sorted(v)) for v in group.values())
        return dict(status="CENTRAL_DIRECTORY_READ",publisher_size=size,publisher_md5=PINS[name],member_count=len(members),
                    file_types=dict(exts),label_workbook_counts=dict(label_names),generic_vin_block_groups=dict(blocks),
                    range_bytes_read=r.downloaded,full_payload_hash_verified=False,member_contents_read=False)
def run(output):
    with urllib.request.urlopen(urllib.request.Request(RECORD,headers=UA),timeout=60) as res:
        data=res.read(4*1024*1024+1)
    if len(data)>4*1024*1024:raise ValueError("metadata budget exceeded")
    rec=json.loads(data)
    if str(rec["id"])!="10656500":raise ValueError("record identity")
    files={f["key"]:f for f in rec["files"]};results={}
    for name in PINS:
        try:results[name]=inventory(name,files[name])
        except Exception as e:results[name]=dict(status="BLOCKED",error_type=type(e).__name__,reason=str(e))
    z=dict(status="CAO_CANDIDATE_ARCHIVE_INVENTORY",record=10656500,results=results,
           labels_opened=False,pickle_deserialized=False,independent_cohort_admitted=False)
    with output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
    if any(v["status"]=="BLOCKED" for v in results.values()):raise SystemExit(2)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
