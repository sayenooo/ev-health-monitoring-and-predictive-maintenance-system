"""Label-blind smallest-member sample, one per QAS archive.
Never unpickle. Parse only a known contiguous double tensor storage layout.
No identity proof, no representative fleet sample, no model evaluation.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path,PurePosixPath
import pickletools
import re
import struct
import time
import urllib.error
import urllib.request
import zipfile
import numpy as np
from audit_cao_candidate_archive_inventory import RECORD,PINS,UA

MAX_RAW=64*1024**2
MAX_RANGE=64*1024**2
EXPECTED={"QAS_1.zip":(81,47894816),"QAS_2.zip":(80,47981216),"QAS_3.zip":(80,48163016),"QAS_4.zip":(70,48175616),"QAS_5.zip":(82,13586816)}
class BoundedReader(io.RawIOBase):
    def __init__(self,url,size):
        self.url=url;self.size=size;self.pos=0;self.downloaded=0
    def readable(self):return True
    def seekable(self):return True
    def tell(self):return self.pos
    def seek(self,off,whence=0):
        self.pos=off if whence==0 else self.pos+off if whence==1 else self.size+off
        if self.pos<0:raise ValueError("negative offset")
        return self.pos
    def read(self,n=-1):
        n=self.size-self.pos if n<0 else min(n,self.size-self.pos)
        if n<=0:return b""
        if n>MAX_RANGE or self.downloaded+n>MAX_RANGE:raise ValueError("range budget")
        out=[]
        while n:
            take=min(n,4*1024**2);start=self.pos;end=start+take-1
            req=urllib.request.Request(self.url,headers={**UA,"Range":f"bytes={start}-{end}"})
            for attempt in range(3):
                try:
                    with urllib.request.urlopen(req,timeout=90) as s:
                        if s.status!=206 or s.headers.get("Content-Range")!=f"bytes {start}-{end}/{self.size}":raise ValueError("invalid range response")
                        data=s.read(take+1)
                    if len(data)!=take:raise ValueError("range length")
                    break
                except (urllib.error.URLError,TimeoutError):
                    if attempt==2:raise
                    time.sleep(2**attempt)
            out.append(data);self.pos+=take;self.downloaded+=take;n-=take
        return b"".join(out)

def parse(stream):
    result=[]
    for op,arg,_ in pickletools.genops(stream):
        if len(result)>=150:raise ValueError("opcode budget")
        result.append((op.name,arg))
    return result

def normalized(ops):
    return [("INT" if op in ("BININT","BININT1","BININT2","LONG1","LONG4") else
             "BYTES" if op in ("BINBYTES","BINBYTES8","SHORT_BINBYTES") else op)
            for op,_ in ops if op not in ("FRAME","MEMOIZE","BINPUT","LONG_BINPUT")]

OUTER="PROTO SHORT_BINUNICODE SHORT_BINUNICODE STACK_GLOBAL MARK SHORT_BINUNICODE SHORT_BINUNICODE STACK_GLOBAL BYTES TUPLE1 REDUCE INT INT INT TUPLE2 INT INT TUPLE2 NEWFALSE SHORT_BINUNICODE SHORT_BINUNICODE STACK_GLOBAL EMPTY_TUPLE REDUCE TUPLE REDUCE STOP".split()

def extract(raw):
    if len(raw)>MAX_RAW:raise ValueError("raw budget")
    s=io.BytesIO(raw);ops=parse(s)
    if s.tell()!=len(raw) or normalized(ops)!=OUTER:raise ValueError("unknown outer layout")
    strings=[a for op,a in ops if op=="SHORT_BINUNICODE"]
    if strings!=["torch._utils","_rebuild_tensor_v2","torch.storage","_load_from_bytes","collections","OrderedDict"]:raise ValueError("unknown constructor tokens")
    integers=[a for op,a in ops if op in ("BININT","BININT1","BININT2","LONG1","LONG4")]
    if len(integers)!=5:raise ValueError("unknown tensor layout")
    offset,rows,cols,stride0,stride1=integers
    if offset!=0 or cols!=225 or (stride0,stride1)!=(cols,1) or not 0<rows<=MAX_RAW//(cols*8):raise ValueError("noncontiguous or unexpected shape")
    blobs=[a for op,a in ops if op in ("BINBYTES","BINBYTES8","SHORT_BINBYTES")]
    if len(blobs)!=1:raise ValueError("storage count")
    s=io.BytesIO(blobs[0]);h=[parse(s) for _ in range(5)]
    if normalized(h[0])!=["PROTO","INT","STOP"] or [a for op,a in h[0] if op=="LONG1"]!=[0x1950A86A20F9469CFC6C]:raise ValueError("storage magic")
    if normalized(h[1])!=["PROTO","INT","STOP"] or ("BININT2",1001) not in h[1]:raise ValueError("storage protocol")
    if ("BINUNICODE","little_endian") not in h[2] or ("NEWTRUE",None) not in h[2]:raise ValueError("storage endian")
    if normalized(h[3])!="PROTO MARK BINUNICODE GLOBAL BINUNICODE BINUNICODE INT NONE TUPLE BINPERSID STOP".split():raise ValueError("storage descriptor layout")
    if [a for op,a in h[3] if op=="GLOBAL"]!=["torch DoubleStorage"]:raise ValueError("storage dtype")
    st=[a for op,a in h[3] if op=="BINUNICODE"]
    if len(st)!=3 or st[0]!="storage" or not re.fullmatch(r"cpu|cuda:[0-9]{1,3}",st[2]):raise ValueError("storage metadata")
    # Device tag is metadata only. Raw storage is decoded on CPU, no device allocation.
    if [a for op,a in h[3] if op in ("BININT","BININT1","BININT2","LONG1","LONG4")]!=[rows*cols]:raise ValueError("storage descriptor count")
    if normalized(h[4])!="PROTO EMPTY_LIST BINUNICODE APPEND STOP".split() or [a for op,a in h[4] if op=="BINUNICODE"]!=[st[1]]:raise ValueError("storage key")
    count=struct.unpack("<q",s.read(8))[0];payload=s.read()
    if count!=rows*cols or len(payload)!=count*8:raise ValueError("storage byte length")
    return np.frombuffer(payload,dtype="<f8").reshape(rows,cols), st[2]

def stats(x):
    v=x[np.isfinite(x)]
    return dict(values=int(x.size),finite=int(v.size),minimum=float(v.min()) if v.size else None,maximum=float(v.max()) if v.size else None)

def qc(a):
    cells=a[:,2:112];temp,soc,current=a[:,-3:].T
    finite=np.isfinite(cells).all(axis=1)
    descriptive=finite&(cells>=2).all(axis=1)&(cells<=4.5).all(axis=1)
    good_i=np.isfinite(current)&(current>-900)&(np.abs(current)<=1000)
    good_soc=np.isfinite(soc)&(soc>=0)&(soc<=1)
    good_t=np.isfinite(temp)&(temp>=-40)&(temp<=150)
    # The screen is descriptive, not an outcome-dependent exclusion or model input.
    return dict(rows=len(a),columns=a.shape[1],voltage=stats(cells),temperature_scalar=stats(temp),
                soc_fraction=stats(soc),current_native=stats(current),
                finite_cell_rows=int(finite.sum()),voltage_screen_rows=int(descriptive.sum()),
                below_2V_rows=int((finite&(cells<2).any(axis=1)).sum()),
                current_screen_rows=int(good_i.sum()),soc_screen_rows=int(good_soc.sum()),
                temp_screen_rows=int(good_t.sum()),joint_descriptive_rows=int((descriptive&good_i&good_soc&good_t).sum()),
                source_temperature_extrema_available=False,source_clock_available=False,
                channel_mapping_verified=False)

def run(name,output):
    with urllib.request.urlopen(urllib.request.Request(RECORD,headers=UA),timeout=60) as src:
        raw=src.read(4*1024**2+1)
    if len(raw)>4*1024**2:raise ValueError("metadata budget")
    rec=json.loads(raw)
    if str(rec["id"])!="10656500":raise ValueError("source record")
    f=next(x for x in rec["files"] if x["key"]==name)
    if f["checksum"]!="md5:"+PINS[name]:raise ValueError("source pin")
    r=BoundedReader("https://zenodo.org/records/10656500/files/"+name+"?download=1",f["size"])
    with zipfile.ZipFile(r) as z:
        ms=[m for m in z.infolist() if PurePosixPath(m.filename).name=="vin_2.pkl"]
        count,smallest=EXPECTED[name]
        if len(ms)!=count:raise ValueError("archive group drift")
        m=min(ms,key=lambda m:(m.file_size,hashlib.sha256(m.filename.encode()).digest()))
        if m.file_size!=smallest or m.file_size>MAX_RAW or m.compress_size>MAX_RANGE-1024**2:raise ValueError("sample size drift/budget")
        data=z.read(m)
    sha=hashlib.sha256(data).hexdigest()
    if name=="QAS_5.zip" and sha!="0393e2f3aab9302de638d560ecf399e562f46716e4e773b8faa2cf79d14e270c":raise ValueError("reference sample mismatch")
    a,device_tag=extract(data)
    receipt=dict(status="QAS_SAMPLE_NUMERIC_QC",archive=name,release_groups=count,member_sha256=sha,member_bytes=len(data),
                 member_crc_verified=True,range_bytes=r.downloaded,serialized_device_tag=device_tag,qc=qc(a),sampling="smallest tensor per archive",
                 full_archive_hash_verified=False,pickle_executed=False,labels_opened=False,
                 physical_independence_verified=False,model_scored=False,nc2023_overlap_tested=False)
    with output.open("x") as out:json.dump(receipt,out,indent=2,allow_nan=False)
    print(json.dumps(receipt,indent=2,allow_nan=False),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--archive",choices=EXPECTED,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();run(a.archive,a.output)
