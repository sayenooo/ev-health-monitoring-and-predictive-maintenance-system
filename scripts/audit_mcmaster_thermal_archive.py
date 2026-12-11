"""Pinned McMaster v1 original archive acquisition and bounded schema inspection."""
import hashlib
import io
import json
import zipfile
from pathlib import PurePosixPath
from audit_mcmaster_thermal_source import ROOT, DOI, fetch

PINS = {
    885719: ("Drive Cycle Data.zip",96371852,"0702c6bd6d53d69202d9a579b1b155a7"),
    885828: ("README.txt",7247,"8560ed7afa1077a2d66a16fb1f5771bb"),
}
def main():
    receipts=[]
    archive=None
    for fid,(name,size,md5) in PINS.items():
        payload=fetch(ROOT+"access/datafile/"+str(fid)+"?format=original",size)
        if len(payload)!=size or hashlib.md5(payload).hexdigest()!=md5:
            raise ValueError("publisher pin mismatch: "+name)
        receipt={"file_id":fid,"filename":name,"bytes":len(payload),"md5":md5,"sha256":hashlib.sha256(payload).hexdigest()}
        if name.endswith(".zip"):
            archive=payload
        else:
            readme=payload.decode("utf-8-sig",errors="strict")
            receipt["line_count"]=len(readme.splitlines())
            print("README_SCHEMA_REVIEW",readme[:10000],flush=True)
        receipts.append(receipt)
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        infos=z.infolist()
        if len(infos)>5000 or sum(i.file_size for i in infos)>2*1024**3:
            raise ValueError("archive expansion cap")
        if len({i.filename for i in infos})!=len(infos):
            raise ValueError("duplicate archive member")
        if any(i.flag_bits&1 or i.filename.startswith("/") or ".." in PurePosixPath(i.filename).parts for i in infos):
            raise ValueError("unsafe archive member")
        if z.testzip() is not None:
            raise ValueError("archive CRC failed")
        members=[]
        for i in infos:
            if i.is_dir():continue
            m={"name":i.filename,"bytes":i.file_size,"crc32":format(i.CRC,"08x")}
            with z.open(i) as f:
                head=f.read(520)
            m["matlab_v5_header"]=head.startswith(b"MATLAB 5.0 MAT-file")
            sig=b"\x89HDF\r\n\x1a\n"
            m["hdf5_signature_at_start_or_512"]=head.startswith(sig) or head[512:520]==sig
            m["extension"]=PurePosixPath(i.filename).suffix.lower()
            members.append(m)
    out={"doi":DOI,"version":"1.0","files_verified":receipts,"zip_crc_pass":True,
         "archive_file_members":len(members),"archive_uncompressed_bytes":sum(m["bytes"] for m in members),
         "members":members,"raw_data_published":False,"matlab_code_executed":False,
         "signal_schema_verified":False,"physical_fault_labels_verified":False,"oem_threshold_verified":False,
         "original_thermal_target_validated":False,"independent_field_validation":False}
    print(json.dumps(out,sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":
    main()
