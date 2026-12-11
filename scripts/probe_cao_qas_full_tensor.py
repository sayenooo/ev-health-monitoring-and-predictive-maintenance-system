"""Static inspection of one full QAS5 member; no unpickling or telemetry export."""
import argparse
import hashlib
import io
import json
from pathlib import Path,PurePosixPath
import pickletools
import urllib.request
import zipfile
from audit_cao_candidate_archive_inventory import RECORD,PINS,UA,RangeReader

class ChunkReader(RangeReader):
    def read(self,n=-1):
        n=self.size-self.pos if n<0 else min(n,self.size-self.pos)
        if n<=0:return b""
        if n>24*1024*1024:raise ValueError("member request exceeds budget")
        return b"".join(super(ChunkReader,self).read(min(4*1024*1024,n-i)) for i in range(0,n,4*1024*1024))

def tokens(raw,limit=150):
    stream=io.BytesIO(raw);out=[];blobs=[]
    for op,arg,pos in pickletools.genops(stream):
        if len(out)>=limit:raise ValueError("opcode budget")
        item={"op":op.name}
        if isinstance(arg,bytes):
            item["bytes"]=len(arg);blobs.append(arg)
        elif isinstance(arg,int):item["integer"]=arg
        elif isinstance(arg,str):
            # Only known serializer vocabulary, not free text or source IDs.
            if arg in ("torch._utils","_rebuild_tensor_v2","_rebuild_tensor","torch.storage","_load_from_bytes","collections","OrderedDict","storage","cpu","torch","FloatStorage","DoubleStorage","LongStorage","little_endian","protocol_version","type_sizes","short","int","long"):
                item["token"]=arg
            else:item["string_length"]=len(arg)
        out.append(item)
    return out,blobs,stream.tell()

def run(output):
    with urllib.request.urlopen(urllib.request.Request(RECORD,headers=UA),timeout=60) as s:
        raw=s.read(4*1024*1024+1)
    if len(raw)>4*1024*1024:raise ValueError("metadata budget")
    rec=json.loads(raw);name="QAS_5.zip"
    if str(rec["id"])!="10656500":raise ValueError("record")
    f=next(x for x in rec["files"] if x["key"]==name)
    if f["checksum"]!="md5:"+PINS[name]:raise ValueError("source pin")
    reader=ChunkReader("https://zenodo.org/records/10656500/files/"+name+"?download=1",f["size"])
    with zipfile.ZipFile(reader) as z:
        candidates=[m for m in z.infolist() if PurePosixPath(m.filename).name=="vin_2.pkl"]
        m=min(candidates,key=lambda x:(x.file_size,hashlib.sha256(x.filename.encode()).digest()))
        if m.file_size!=13586816 or m.compress_size>24*1024*1024:raise ValueError("previous sample or budget changed")
        data=z.read(m)
    outer,blobs,used=tokens(data)
    if used!=len(data):raise ValueError("outer trailing bytes")
    embedded=[]
    for blob in blobs:
        if len(blob)<1024:continue
        offset=0;parts=[]
        for _ in range(5):
            ops,_,size=tokens(blob[offset:])
            parts.append(ops);offset+=size
        embedded.append(dict(bytes=len(blob),header_streams=parts,header_bytes=offset,remaining_bytes=len(blob)-offset))
    receipt=dict(status="QAS_FULL_STATIC_TENSOR_PROBE",archive=name,member_bytes=len(data),member_sha256=hashlib.sha256(data).hexdigest(),
       member_crc_verified=True,range_bytes=reader.downloaded,outer_opcodes=outer,embedded_storage_headers=embedded,
       pickle_executed=False,labels_opened=False,numeric_values_compared=False,physical_independence_verified=False)
    with output.open("x") as f:json.dump(receipt,f,indent=2,allow_nan=False)
    print(json.dumps(receipt,indent=2,allow_nan=False),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
