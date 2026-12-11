"""Verify publisher files and inspect workbook schema. No label conversion or model fitting."""
import argparse,hashlib,json,urllib.request,urllib.parse,tempfile,zipfile
from pathlib import Path
import openpyxl
API="https://data.mendeley.com/public-api/datasets/c7gg94tmvz/files?folder_id=root&version=3"
PINS={
 "processed_data.xlsx":("662879c2-cd93-4fad-81c3-c2c1e5412c9e",116643732,"e4dff6c568a0031188e964ddf63abdcfaefff15f3f0406638b7dd7b180f01ff1"),
 "processed_data_longer_than_30.xlsx":("0bd6856e-41e5-45a4-ab75-e9f1273dff85",103137520,"8d7c676bbf2042a4cc8124d12aa5652b6a335bc43e3d4d984e819a0078e08c70"),
 "Readme.txt":("77179ce8-2b20-465e-888b-901e8acbfc55",2250,"0a535074de55e4d10592266fbbce588132d37f60ba5192b6b6812e0b128115b2")}
UA={"User-Agent":"HealthCar academic source audit","Accept-Encoding":"identity"}
def require(ok,msg):
    if not ok:raise ValueError(msg)
def request(url):
    require(urllib.parse.urlparse(url).scheme=="https","publisher download must use HTTPS")
    return urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=120)
def run():
    with request(API) as f:
        raw=f.read(8*1024**2+1)
    require(len(raw)<=8*1024**2,"metadata budget")
    files={x["filename"]:x for x in json.loads(raw)}
    require(set(files)==set(PINS),"unexpected file inventory")
    out=[]
    with tempfile.TemporaryDirectory() as d:
        for name,(fid,size,sha) in PINS.items():
            e=files[name];c=e["content_details"]
            require(e["id"]==fid and e["size"]==size and c["sha256_hash"]==sha,"metadata pin changed")
            url=c.get("download_url")
            require(isinstance(url,str) and url.startswith("https://"),"missing public download URL")
            p=Path(d)/name;h=hashlib.sha256();n=0
            with request(url) as f,p.open("xb") as w:
                while chunk:=f.read(1024**2):
                    n+=len(chunk);require(n<=size,"download size limit");h.update(chunk);w.write(chunk)
            require(n==size and h.hexdigest()==sha,"payload SHA-256/size mismatch")
            item=dict(file=name,bytes=n,sha256=sha,publisher_hash_verified=True)
            if name.endswith(".xlsx"):
                with zipfile.ZipFile(p) as z:
                    require(sum(m.file_size for m in z.infolist())<=4*1024**3,"uncompressed workbook budget")
                    require(z.testzip() is None,"XLSX CRC failure")
                w=openpyxl.load_workbook(p,read_only=True,data_only=True,keep_links=False)
                try:
                    item["sheets"]=[dict(name=s.title,declared_rows=s.max_row,declared_columns=s.max_column,header=[str(x) if x is not None else None for x in next(s.iter_rows(min_row=1,max_row=1,values_only=True))]) for s in w]
                finally:w.close()
                item["crc_verified"]=True
            else:
                # Do not publish full text; record structural hints only.
                t=p.read_text(encoding="utf-8-sig",errors="replace").lower()
                item["readme_terms_present"]={k:k in t for k in ("fault","session","station","soc","temperature","label","termination","timestamp","current","voltage","30")}
            out.append(item);print("verified",name,n,flush=True)
    return dict(status="AUTOSUN_V3_PAYLOAD_SCHEMA_AUDIT",files=out,full_numeric_census=False,
        row_counts_independently_scanned=False,termination_target_verified=False,report_clocks_verified=False,physical_network_independence_verified=False,model_scored=False,scientific_acceptance=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();z=run()
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
