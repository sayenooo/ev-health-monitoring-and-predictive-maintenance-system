"""Source acquisition only: no model fitting, no extraction/execution of archive code."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import tempfile
import urllib.request
import zipfile

ZENODO="https://zenodo.org/api/records/13974503"
NAME="PMSM-inverter-fault-diagnosis-1.0.0.zip"
MD5="e0acdb4a253217d2f8548f37bc67b783"
CORA="https://dataverse.csuc.cat/api/datasets/:persistentId/?persistentId=doi:10.34810/DATA3204"
LIMIT=10*1024*1024

def get(url,limit=LIMIT):
    req=urllib.request.Request(url,headers={"User-Agent":"HealthCar academic provenance audit","Accept":"*/*"})
    with urllib.request.urlopen(req,timeout=60) as src:
        data=src.read(limit+1)
    if len(data)>limit:raise ValueError("source exceeds bounded metadata/archive size")
    return data

def bench():
    record=json.loads(get(ZENODO))
    if str(record["id"])!="13974503":raise ValueError("record identity mismatch")
    entry=next(x for x in record["files"] if x["key"]==NAME)
    if entry["checksum"]!="md5:"+MD5:raise ValueError("publisher checksum mismatch")
    url="https://zenodo.org/records/13974503/files/"+NAME+"?download=1"
    data=get(url)
    if len(data)!=entry["size"] or hashlib.md5(data).hexdigest()!=MD5:raise ValueError("archive checksum mismatch")
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/NAME;p.write_bytes(data)
        with zipfile.ZipFile(p) as z:
            members=z.infolist()
            if len(members)>10000 or sum(m.file_size for m in members)>100*1024*1024:raise ValueError("archive expansion budget")
            if len({m.filename for m in members})!=len(members):raise ValueError("duplicate member")
            for m in members:
                q=PurePosixPath(m.filename)
                if q.is_absolute() or ".." in q.parts or "\\" in m.filename:raise ValueError("unsafe member")
            if z.testzip() is not None:raise ValueError("CRC failure")
            rows=[dict(path=m.filename,bytes=m.file_size,crc32=f"{m.CRC:08x}") for m in members if not m.is_dir()]
    return dict(status="ARCHIVE_VERIFIED",doi="10.5281/zenodo.13974503",version=record["metadata"].get("version"),license=record["metadata"].get("license"),bytes=len(data),md5=MD5,sha256=hashlib.sha256(data).hexdigest(),members=rows,member_count=len(rows),source_domain="bench_PMSM_MOSFET_inverter",raw_data_published=False,eligible_whole_EV_inverter=False)

def cora():
    record=json.loads(get(CORA))
    d=record["data"];v=d["latestVersion"]
    if str(d.get("persistentUrl","")).lower().rstrip("/").split("doi.org/")[-1]!="10.34810/data3204" and str(v.get("datasetPersistentId","")).lower()!="doi:10.34810/data3204":
        raise ValueError("CORA persistent identifier not confirmed")
    files=[dict(name=f["dataFile"]["filename"],file_id=f["dataFile"]["id"],size=f["dataFile"].get("filesize"),checksum=f["dataFile"].get("checksum"),restricted=bool(f.get("restricted",False))) for f in v["files"]]
    return dict(status="METADATA_VERIFIED",doi="10.34810/data3204",version=f'{v.get("versionNumber")}.{v.get("versionMinorNumber")}',license=v.get("license"),files=files,file_count=len(files),bytes_total=sum(f["size"] or 0 for f in files),data_downloaded=False,source_domain="accelerated_IGBT_module_aging",eligible_whole_EV_inverter=False)

def run(output):
    z=dict(status="EXTERNAL_DRIVE_ACQUISITION_SCREEN",sources={},models_trained=False,scientific_acceptance=False)
    for name,fn in (("pmsm_bench",bench),("cora_igbt",cora)):
        try:z["sources"][name]=fn()
        except Exception as exc:z["sources"][name]=dict(status="BLOCKED",error_type=type(exc).__name__,error=str(exc))
    with output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
    if any(x["status"]=="BLOCKED" for x in z["sources"].values()):raise SystemExit(2)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
