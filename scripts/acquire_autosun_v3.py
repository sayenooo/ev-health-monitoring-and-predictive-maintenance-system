"""Acquire published Autosun v3 XLSX files without publishing raw data.
Bounded anonymous download, checksum/ZIP validation, workbook schema inventory.
No target inference, fitting or independent-cohort admission.
"""
import argparse,hashlib,json,tempfile,urllib.request,urllib.parse,zipfile,collections
from pathlib import Path,PurePosixPath
import xml.etree.ElementTree as ET

API="https://data.mendeley.com/public-api/datasets/c7gg94tmvz/files?folder_id=root&version=3"
EXPECTED={"processed_data.xlsx","processed_data_longer_than_30.xlsx"}
LIMIT=600*1024**2
UA={"User-Agent":"HealthCar academic source audit","Accept-Encoding":"identity"}
def req(url):
    return urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=120)
def require(ok,msg):
    if not ok:raise ValueError(msg)
def run(output):
    with req(API) as r:
        raw=r.read(4*1024**2+1)
    require(len(raw)<=4*1024**2,"metadata size")
    metadata=json.loads(raw)
    files=metadata if isinstance(metadata,list) else metadata.get("files",[])
    require(isinstance(files,list),"file metadata")
    inventory=[dict(name=f.get("filename",f.get("name")),id=f.get("id"),size=f.get("size"),content_details=f.get("content_details")) for f in files]
    print("PUBLISHER FILE INVENTORY",json.dumps(inventory,default=str),flush=True)
    matches=[f for f in files if f.get("filename",f.get("name")) in EXPECTED]
    require(len(matches)==2 and {f.get("filename",f.get("name")) for f in matches}==EXPECTED,"expected publisher files not located")
    results=[]
    with tempfile.TemporaryDirectory(prefix="autosun-v3-") as tmp:
        for f in matches:
            name=f.get("filename",f.get("name"));details=f.get("content_details") or {}
            url=details.get("download_url") or f.get("download_url")
            require(isinstance(url,str) and urllib.parse.urlsplit(url).scheme=="https","publisher download URL missing")
            size=details.get("size",f.get("size"))
            if size is not None:require(0<int(size)<=LIMIT,"publisher size exceeds bound")
            expected_sha=details.get("sha256_hash") or f.get("sha256_hash") or details.get("sha256") or f.get("sha256")
            p=Path(tmp)/name;h=hashlib.sha256();n=0
            with req(url) as src,p.open("xb") as dst:
                while True:
                    block=src.read(1024**2)
                    if not block:break
                    n+=len(block);require(n<=LIMIT,"download limit")
                    h.update(block);dst.write(block)
            actual=h.hexdigest()
            if size is not None:require(n==int(size),"publisher size mismatch")
            if expected_sha:require(actual.lower()==str(expected_sha).lower(),"publisher sha256 mismatch")
            with zipfile.ZipFile(p) as z:
                members=z.infolist()
                require(len(members)<=10000 and sum(m.file_size for m in members)<=8*1024**3,"expansion budget")
                for m in members:
                    path=PurePosixPath(m.filename)
                    require(not path.is_absolute() and ".." not in path.parts and "\\" not in m.filename,"unsafe member")
                require(z.testzip() is None,"CRC failure")
                require("xl/workbook.xml" in z.namelist(),"not XLSX")
                ns={"m":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
                wb=ET.fromstring(z.read("xl/workbook.xml"))
                sheets=[s.attrib.get("name") for s in wb.findall(".//m:sheet",ns)]
                ws=[m.filename for m in members if m.filename.startswith("xl/worksheets/sheet") and m.filename.endswith(".xml")]
                require(len(ws)==len(sheets),"worksheet inventory")
                dims=[]
                for path in ws:
                    with z.open(path) as s:
                        for _,el in ET.iterparse(s,events=("start",)):
                            if el.tag.endswith("}dimension"):
                                dims.append(dict(member=path,dimension=el.attrib.get("ref")));break
                            if el.tag.endswith("}sheetData"):
                                dims.append(dict(member=path,dimension=None));break
            results.append(dict(name=name,publisher_file_id=f.get("id"),bytes=n,sha256=actual,publisher_sha256=expected_sha,
                publisher_checksum_verified=bool(expected_sha),publisher_size_verified=size is not None,zip_crc_pass=True,sheets=sheets,sheet_dimensions=dims))
            p.unlink()
            print("ACQUIRED",json.dumps(results[-1]),flush=True)
    receipt=dict(source="Mendeley c7gg94tmvz v3",doi="10.17632/c7gg94tmvz.3",license="CC BY 4.0 per publisher landing page",
        metadata_sha256=hashlib.sha256(raw).hexdigest(),files=results,raw_payload_retained=False,session_labels_audited=False,
        model_fitted=False,independent_cohort_admitted=False,scientific_acceptance=False)
    with output.open("x") as f:json.dump(receipt,f,indent=2,allow_nan=False)
    print(json.dumps(receipt,indent=2,allow_nan=False),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
