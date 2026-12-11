"""Follow-up to full archive partial census. Range member identity is not a new full ZIP hash."""
import argparse,hashlib,json,urllib.request,zipfile
from collections import Counter
from pathlib import Path,PurePosixPath
import audit_cao_qas_sample_matrix as reader
from audit_cao_candidate_archive_inventory import RECORD,PINS,UA
from audit_cao_qas_full_archive import COUNTS,SIGNALS,SIZES
NAME="QAS_5.zip"
OLD_LIMIT=256*1024**2
NEW_LIMIT=512*1024**2
reader.MAX_RAW=NEW_LIMIT
reader.MAX_RANGE=NEW_LIMIT+8*1024**2
def run():
    with urllib.request.urlopen(urllib.request.Request(RECORD,headers=UA),timeout=60) as f:raw=f.read(4*1024**2+1)
    if len(raw)>4*1024**2:raise ValueError("metadata budget")
    rec=json.loads(raw)
    if str(rec["id"])!="10656500":raise ValueError("record")
    f=next(x for x in rec["files"] if x["key"]==NAME)
    if f["checksum"]!="md5:"+PINS[NAME] or f["size"]!=SIZES[NAME]:raise ValueError("publisher pin")
    r=reader.BoundedReader("https://zenodo.org/records/10656500/files/"+NAME+"?download=1",f["size"])
    with zipfile.ZipFile(r) as z:
        ms=[m for m in z.infolist() if PurePosixPath(m.filename).name=="vin_2.pkl"]
        expected,smallest=reader.EXPECTED[NAME]
        if len(ms)!=expected or len({PurePosixPath(m.filename).parent.name for m in ms})!=expected or min(m.file_size for m in ms)!=smallest:raise ValueError("inventory changed")
        large=[m for m in ms if m.file_size>OLD_LIMIT]
        if len(large)!=1:raise ValueError("unexpected oversized member inventory")
        m=large[0]
        if m.file_size>NEW_LIMIT or m.compress_size>NEW_LIMIT:raise ValueError("new bounded budget exceeded")
        raw=z.read(m)
    digest=hashlib.sha256(raw).hexdigest()
    a,device=reader.extract(raw)
    del raw
    counts=Counter();signals={k:dict(values=0,finite=0,minimum=None,maximum=None) for k in SIGNALS}
    for start in range(0,len(a),16384):
        q=reader.qc(a[start:start+16384])
        for k in COUNTS:counts[k]+=q[k]
        for k in SIGNALS:
            s=signals[k];v=q[k]
            for k2 in ("values","finite"):s[k2]+=v[k2]
            for k2,fn in (("minimum",min),("maximum",max)):
                if v[k2] is not None:s[k2]=v[k2] if s[k2] is None else fn(s[k2],v[k2])
    return dict(status="QAS5_OVERSIZE_MEMBER_RANGE_QC",archive=NAME,publisher_md5=PINS[NAME],publisher_size=SIZES[NAME],release_groups=expected,oversized_member_count=1,member_bytes=m.file_size,member_sha256=digest,member_crc_verified=True,serialized_device=device,aggregate_qc=dict(counts),signals=signals,range_bytes_read=r.downloaded,old_limit_bytes=OLD_LIMIT,new_limit_bytes=NEW_LIMIT,full_archive_hash_verified_this_run=False,labels_opened=False,pickle_executed=False,model_scored=False,physical_independence_verified=False,scientific_acceptance=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();z=run()
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
