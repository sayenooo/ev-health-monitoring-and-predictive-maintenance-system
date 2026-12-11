"""Full QAS archive numeric census. One archive per runner; no labels or model outputs exported.
No pickle execution, no independent cohort admission, no numerical NC2023 comparison.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path,PurePosixPath
import shutil
import tempfile
import urllib.request
import zipfile

import audit_cao_qas_sample_matrix as reader
from audit_cao_candidate_archive_inventory import RECORD,PINS,UA

SIZES={"QAS_1.zip":6822055228,"QAS_2.zip":6927601162,"QAS_3.zip":6990430806,"QAS_4.zip":5949401675,"QAS_5.zip":8338767634}
MAX_MEMBER=256*1024**2
reader.MAX_RAW=MAX_MEMBER
COUNTS=("rows","finite_cell_rows","voltage_screen_rows","below_2V_rows","current_screen_rows","soc_screen_rows","temp_screen_rows","joint_descriptive_rows")
SIGNALS=("voltage","temperature_scalar","soc_fraction","current_native")

def acquire(name,dest):
    with urllib.request.urlopen(urllib.request.Request(RECORD,headers=UA),timeout=60) as s:
        raw=s.read(4*1024**2+1)
    if len(raw)>4*1024**2:raise ValueError("metadata budget")
    rec=json.loads(raw)
    if str(rec["id"])!="10656500":raise ValueError("source record")
    f=next(x for x in rec["files"] if x["key"]==name)
    if f["checksum"]!="md5:"+PINS[name] or f["size"]!=SIZES[name]:raise ValueError("publisher pin mismatch")
    if shutil.disk_usage(dest.parent).free < SIZES[name]+2*1024**3:raise ValueError("insufficient runner disk")
    md5=hashlib.md5();sha=hashlib.sha256();n=0
    url="https://zenodo.org/records/10656500/files/"+name+"?download=1"
    with urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=120) as s,dest.open("xb") as out:
        while True:
            block=s.read(4*1024**2)
            if not block:break
            n+=len(block)
            if n>SIZES[name]:raise ValueError("download exceeds publisher size")
            md5.update(block);sha.update(block);out.write(block)
            if n//(512*1024**2)!=(n-len(block))//(512*1024**2):print("downloaded_bytes",n,flush=True)
    if n!=SIZES[name] or md5.hexdigest()!=PINS[name]:raise ValueError("full archive digest mismatch")
    return dict(bytes=n,md5=md5.hexdigest(),sha256=sha.hexdigest(),publisher_md5_verified=True)

def audit(path,name):
    counts=Counter();devices=Counter();blocked=Counter();signals={s:dict(values=0,finite=0,minimum=None,maximum=None) for s in SIGNALS}
    with zipfile.ZipFile(path) as z:
        ms=[m for m in z.infolist() if PurePosixPath(m.filename).name=="vin_2.pkl"]
        expected,smallest=reader.EXPECTED[name]
        if len(ms)!=expected or len({PurePosixPath(m.filename).parent.name for m in ms})!=expected:raise ValueError("release group inventory mismatch")
        if min(m.file_size for m in ms)!=smallest:raise ValueError("member inventory drift")
        ok=0;crc=0;member_hashes=hashlib.sha256()
        for m in sorted(ms,key=lambda x:x.filename):
            try:
                if m.file_size>MAX_MEMBER:raise ValueError("member exceeds memory budget")
                raw=z.read(m);crc+=1
                member_hashes.update(hashlib.sha256(raw).digest())
                a,device=reader.extract(raw);q=reader.qc(a)
                devices[device]+=1;ok+=1
                for k in COUNTS:counts[k]+=q[k]
                for k in SIGNALS:
                    cur=q[k];acc=signals[k]
                    for metric in ("values","finite"):acc[metric]+=cur[metric]
                    for metric,fn in (("minimum",min),("maximum",max)):
                        if cur[metric] is not None:acc[metric]=cur[metric] if acc[metric] is None else fn(acc[metric],cur[metric])
                del a,raw
            except (ValueError,TypeError,OverflowError,zipfile.BadZipFile,MemoryError) as e:
                blocked[type(e).__name__+":"+str(e)[:100]]+=1
            if (ok+sum(blocked.values()))%10==0:print("processed_groups",ok+sum(blocked.values()),"decoded",ok,flush=True)
    return dict(expected_groups=expected,decoded_groups=ok,member_crc_verified_count=crc,
        blocked_groups=expected-ok,blocked_reasons=dict(blocked),aggregate_qc=dict(counts),
        signals=signals,serialized_device_counts=dict(devices),ordered_member_digest_set_sha256=member_hashes.hexdigest(),
        labels_opened=False,pickle_executed=False,model_scored=False,physical_independence_verified=False,
        original_clock_available=False,temperature_extrema_available=False,channel_mapping_verified=False)

def run(name,output):
    with tempfile.TemporaryDirectory(prefix="qas-full-") as tmp:
        p=Path(tmp)/name
        pin=acquire(name,p)
        q=audit(p,name)
    receipt=dict(status="QAS_FULL_ARCHIVE_NUMERIC_CENSUS" if q["blocked_groups"]==0 else "BLOCKED_PARTIAL_CENSUS",archive=name,
        archive_identity=pin,**q)
    with output.open("x") as out:json.dump(receipt,out,indent=2,allow_nan=False)
    print(json.dumps(receipt,indent=2,allow_nan=False),flush=True)
    if q["blocked_groups"]:raise SystemExit(2)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--archive",choices=SIZES,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();run(a.archive,a.output)
