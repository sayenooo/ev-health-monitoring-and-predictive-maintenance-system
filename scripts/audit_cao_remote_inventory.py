"""Bounded public ZIP central-directory audit; no telemetry or outcomes extracted."""
import argparse
import io
import json
import re
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

RECORD=10656500
NAMES=("DTI.zip","GIS.zip",*(f"QAS_{n}.zip" for n in range(1,6)))
class RemoteZip(io.RawIOBase):
    def __init__(self,url,size,budget=16*1024*1024):
        self.url=url;self.size=size;self.pos=0;self.budget=budget;self.downloaded=0;self.etag=None
    def readable(self):return True
    def seekable(self):return True
    def tell(self):return self.pos
    def seek(self,offset,whence=0):
        pos=offset if whence==0 else self.pos+offset if whence==1 else self.size+offset if whence==2 else -1
        if pos<0:raise ValueError("negative seek")
        self.pos=pos;return pos
    def read(self,n=-1):
        end=self.size if n<0 else min(self.size,self.pos+n)
        if end<=self.pos:return b""
        count=end-self.pos
        if self.downloaded+count>self.budget:raise ValueError("range byte budget exceeded")
        req=urllib.request.Request(self.url,headers={"Range":f"bytes={self.pos}-{end-1}","Accept-Encoding":"identity"})
        if self.etag:req.add_header("If-Match",self.etag)
        with urllib.request.urlopen(req,timeout=45) as response:
            if response.status!=206 or response.headers.get("Content-Range")!=f"bytes {self.pos}-{end-1}/{self.size}":
                raise ValueError("range response does not match requested bytes")
            etag=response.headers.get("ETag")
            if self.etag and etag!=self.etag:raise ValueError("remote ETag changed")
            if etag:self.etag=etag
            b=response.read(count+1)
        if len(b)!=count:raise ValueError("short/oversized range response")
        self.pos=end;self.downloaded+=count;return b

def inventory(entry):
    size=int(entry["size"])
    stream=RemoteZip(entry["links"]["self"],size)
    with zipfile.ZipFile(stream) as z:
        names=[i.filename for i in z.infolist() if not i.is_dir()]
        if len(names)!=len(set(names)):raise ValueError("duplicate path")
        if any(PurePosixPath(n).is_absolute() or ".." in PurePosixPath(n).parts for n in names):raise ValueError("unsafe path")
        groups={}
        for n in names:
            p=PurePosixPath(n)
            if p.name in ("vin_1.pkl","vin_2.pkl","vin_3.pkl"):
                groups.setdefault(str(p.parent),set()).add(p.name)
        label_files=[n for n in names if PurePosixPath(n).name.lower()=="labels.xls"]
        from collections import Counter
        return dict(name=entry["key"],publisher_size=size,publisher_checksum=entry["checksum"],bytes_retrieved=stream.downloaded,
            member_count=len(names),vehicle_folder_count=len(groups),complete_triplets=sum(len(v)==3 for v in groups.values()),
            incomplete_triplets=sum(len(v)!=3 for v in groups.values()),label_file_count=len(label_files),
            extensions=dict(Counter(PurePosixPath(n).suffix.lower() for n in names)),folder_ids=list(sorted(groups)))

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    with urllib.request.urlopen(f"https://zenodo.org/api/records/{RECORD}",timeout=45) as r:meta=json.load(r)
    files={x["key"]:x for x in meta["files"]}
    if set(NAMES)!=set(files):raise ValueError("unexpected publisher file set")
    results=[];errors=[];groups={}
    for name in NAMES:
        try:
            d=inventory(files[name]);groups[name]=set(d.pop("folder_ids"));results.append(d)
        except Exception as e:
            errors.append(dict(archive=name,error_type=type(e).__name__,error=str(e)[:300]))
    qas=[name for name in NAMES if name.startswith("QAS") and name in groups]
    # Compare last folder names only within QAS, not across manufacturer partitions.
    qas_ids=[PurePosixPath(x).name for name in qas for x in groups[name]]
    result=dict(record=RECORD,archives=results,errors=errors,qas_archives_inspected=len(qas),
        qas_vehicle_folders=len(qas_ids),qas_distinct_folder_ids=len(set(qas_ids)),
        full_archive_hash_verified=False,telemetry_downloaded=False,individual_labels_opened=False,
        physical_identity_adjudicated=False,field_cohort_admitted=False)
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2),flush=True)
    if errors:raise SystemExit(1)
if __name__=="__main__":main()
