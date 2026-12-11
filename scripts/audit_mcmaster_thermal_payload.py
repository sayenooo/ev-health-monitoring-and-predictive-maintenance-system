"""Pinned McMaster thermal dataset payload inventory; no execution of publisher code."""
import hashlib
import json
import tempfile
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath
from collections import Counter
from audit_mcmaster_thermal_source import ROOT

PINS = {
    "Drive Cycle Data.zip": (885719,96371852,"0702c6bd6d53d69202d9a579b1b155a7"),
    "README.txt": (885828,7247,"8560ed7afa1077a2d66a16fb1f5771bb"),
}

def download(path, spec):
    ident,size,md5=spec
    m,s=hashlib.md5(),hashlib.sha256()
    n=0
    req=urllib.request.Request(ROOT+"access/datafile/"+str(ident),headers={"User-Agent":"HealthCar academic source audit","Accept-Encoding":"identity"})
    with urllib.request.urlopen(req,timeout=120) as f,path.open("xb") as out:
        while True:
            block=f.read(1024*1024)
            if not block:break
            n+=len(block)
            if n>size:raise ValueError("publisher size exceeded")
            m.update(block);s.update(block);out.write(block)
    if n!=size or m.hexdigest()!=md5:raise ValueError("publisher byte identity mismatch")
    return {"file_id":ident,"bytes":n,"md5":m.hexdigest(),"sha256":s.hexdigest()}

def inventory(path):
    with zipfile.ZipFile(path) as z:
        entries=z.infolist()
        if len(entries)>10000 or sum(x.file_size for x in entries)>2*1024**3:
            raise ValueError("ZIP expansion budget exceeded")
        names=set()
        rows=[]
        for x in entries:
            p=PurePosixPath(x.filename)
            if p.is_absolute() or ".." in p.parts or "\\" in x.filename or x.filename in names:
                raise ValueError("unsafe or ambiguous ZIP member")
            names.add(x.filename)
            if x.is_dir():continue
            if x.flag_bits&1:raise ValueError("encrypted member")
            rows.append({"member":x.filename,"bytes":x.file_size,"crc32":format(x.CRC,"08x"),
                         "extension":p.suffix.lower()})
        if not rows or z.testzip() is not None:raise ValueError("ZIP CRC failed")
        return {"members":rows,"file_members":len(rows),"uncompressed_bytes":sum(x["bytes"] for x in rows),
                "extensions":dict(Counter(x["extension"] for x in rows)),"crc_verified":True}

def main():
    with tempfile.TemporaryDirectory(prefix="mcmaster-thermal-") as tmp:
        p=Path(tmp)
        pins={name:download(p/name,spec) for name,spec in PINS.items()}
        data=inventory(p/"Drive Cycle Data.zip")
        readme=(p/"README.txt").read_text(encoding="utf-8-sig",errors="replace")
        print(json.dumps({"doi":"10.5683/SP3/THZTJC","version":"1.0","source_pins":pins,
             "archive":data,"readme_line_count":len(readme.splitlines()),
             "readme_keyword_line_numbers":[k+1 for k,line in enumerate(readme.splitlines()) if any(term in line.lower() for term in ("fault","temperature","cooling","simulat","experiment","time"))],
             "model_code_executed":False,"numeric_data_scored":False,"manufacturer_threshold_verified":False,
             "whole_ev_inverter_inlet_compatible":False,"independent_field_validation":False,
             "raw_payload_retained":False},sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":main()
