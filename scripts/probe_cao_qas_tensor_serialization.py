"""Format-only, label-blind QAS sample probe, NOT a physical overlap test."""
import argparse
from collections import Counter
import hashlib
import io
import json
from pathlib import Path,PurePosixPath
import pickletools
import urllib.request
import urllib.error
import time
import zipfile
from audit_cao_candidate_archive_inventory import RECORD,PINS,UA,RangeReader

def static_ops(raw):
    op_counts=Counter();global_names=set();stream_sizes=[];stream=io.BytesIO(raw)
    # Only opcode parsing; never pickle.load, torch.load, or construct objects.
    for _ in range(8):
        start=stream.tell()
        if start>=len(raw):break
        try:
            for op,arg,pos in pickletools.genops(stream):
                op_counts[op.name]+=1
                if op.name=="GLOBAL":
                    global_names.add(str(arg))
            stream_sizes.append(stream.tell()-start)
        except (ValueError,UnicodeError,OverflowError) as e:
            return dict(opcode_counts=dict(op_counts),global_constructor_tokens=sorted(global_names),
                        complete_pickle_streams=len(stream_sizes),stream_sizes=stream_sizes,
                        static_parser_stopped=type(e).__name__)
    return dict(opcode_counts=dict(op_counts),global_constructor_tokens=sorted(global_names),
                complete_pickle_streams=len(stream_sizes),stream_sizes=stream_sizes,static_parser_stopped=None)

def inspect(raw):
    if raw.startswith(b"PK\x03\x04"):
        with zipfile.ZipFile(io.BytesIO(raw)) as inner:
            p=[m for m in inner.infolist() if m.filename.endswith("/data.pkl")]
            if len(p)!=1 or p[0].file_size>2*1024*1024:raise ValueError("unexpected torch metadata")
            return dict(format="ZIP_TORCH_CANDIDATE",inner_files=len(inner.infolist()),**static_ops(inner.read(p[0])))
    return dict(format="PICKLE_OR_LEGACY_CANDIDATE",**static_ops(raw))

def run(output):
    with urllib.request.urlopen(urllib.request.Request(RECORD,headers=UA),timeout=60) as src:
        raw=src.read(4*1024*1024+1)
    if len(raw)>4*1024*1024:raise ValueError("metadata budget")
    z=json.loads(raw)
    if z["id"]!=10656500:raise ValueError("record identity")
    files={f["key"]:f for f in z["files"]};results=[]
    for name in sorted(k for k in PINS if k.startswith("QAS_")):
        f=files[name]
        if f["checksum"]!="md5:"+PINS[name]:raise ValueError("publisher pin changed")
        for attempt in range(3):
            try:
                r=RangeReader("https://zenodo.org/records/10656500/files/"+name+"?download=1",f["size"])
                with zipfile.ZipFile(r) as archive:
                    candidates=[m for m in archive.infolist() if PurePosixPath(m.filename).name=="vin_2.pkl"]
                    # Deliberately size-biased format probe; no inference about fleet distribution.
                    eligible=[m for m in candidates if m.compress_size<=4*1024*1024 and m.file_size<=16*1024*1024]
                    if not candidates:raise ValueError("missing vin_2 members")
                    m=min(eligible or candidates,key=lambda m:(m.file_size,hashlib.sha256(m.filename.encode()).digest()))
                    complete=bool(eligible)
                    if complete:
                        data=archive.read(m)
                        detail=inspect(data)
                    else:
                        with archive.open(m) as src:data=src.read(65536)
                        detail=(dict(format="ZIP_PREFIX_ONLY",static_parser_stopped="requires full inner archive")
                                if data.startswith(b"PK\x03\x04") else dict(format="PICKLE_PREFIX_ONLY",**static_ops(data)))
                    results.append(dict(archive=name,eligible_members=len(eligible),all_vin2_members=len(candidates),
                        sample_bytes=len(data),member_uncompressed_bytes=m.file_size,sample_sha256=hashlib.sha256(data).hexdigest(),
                        complete_member_read=complete,member_crc_verified=complete,range_bytes=r.downloaded,**detail))
                break
            except (urllib.error.URLError,zipfile.BadZipFile) as exc:
                if attempt==2:
                    results.append(dict(archive=name,status="BLOCKED_NETWORK_OR_ZIP",error_type=type(exc).__name__,attempts=3))
                else:
                    time.sleep(2**attempt)
    result=dict(status="QAS_STATIC_SERIALIZATION_PROBE",samples=results,
                sampling="smallest bounded vin_2 member or 64 KiB prefix of smallest member; no representative sampling claim",
                labels_opened=False,pickle_executed=False,numeric_values_compared=False,
                nc2023_physical_overlap_verified=False,independent_cohort_admitted=False)
    with output.open("x") as f:json.dump(result,f,indent=2,allow_nan=False)
    print(json.dumps(result,indent=2,allow_nan=False),flush=True)
    if any(x.get("status","").startswith("BLOCKED") for x in results):raise SystemExit(2)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
