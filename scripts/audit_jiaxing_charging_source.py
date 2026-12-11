"""Jiaxing publisher release inventory and CSV structural audit, aggregate only."""
import argparse, csv, hashlib, io, json, tempfile, urllib.request, zipfile
from pathlib import Path

ARTICLE=28182251
VERSION=3
DOI="10.6084/m9.figshare.28182251.v3"
LIMIT=512*1024**2

def request(url):
    return urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"HealthCar-academic-audit"}),timeout=90)

def inspect_csv(stream):
    # Strict decoding of the complete payload; never replace or ignore bytes.
    raw=stream.read(LIMIT+1)
    if len(raw)>LIMIT:raise ValueError("CSV expansion limit")
    errors=[]
    for encoding in ("utf-8-sig","gb18030"):
        try:text=raw.decode(encoding,errors="strict")
        except UnicodeDecodeError as exc:
            errors.append(str(exc));continue
        if "\x00" in text:raise ValueError("unexpected NUL in decoded CSV")
        break
    else:raise ValueError("unsupported CSV encoding: "+"; ".join(errors))
    r=csv.reader(io.StringIO(text,newline=""),strict=True)
    header=next(r)
    if len(set(header))!=len(header):raise ValueError("duplicate column names")
    n=bad=0
    for row in r:
        if not row:continue
        n+=1;bad+=int(len(row)!=len(header))
    return dict(columns=header,rows=n,width_mismatches=bad,encoding=encoding)

def run():
    with request(f"https://api.figshare.com/v2/articles/{ARTICLE}/versions/{VERSION}") as f:
        meta=json.load(f)
    if str(meta.get("doi","")).lower()!=DOI:raise ValueError("version DOI mismatch")
    result=[]
    for x in meta["files"]:
        name=x["name"];size=x["size"];expected=x.get("computed_md5") or x.get("supplied_md5")
        d=dict(name=name,id=x["id"],size=size,publisher_md5=expected)
        if not name.lower().endswith((".zip",".csv")):
            d["status"]="metadata_only";result.append(d);continue
        if size>LIMIT or not expected:raise ValueError("source size or digest")
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"payload";md5=hashlib.md5();sha=hashlib.sha256();n=0
            url=x.get("downloadUrl") or x.get("download_url") or f"https://api.figshare.com/v2/file/download/{int(x['id'])}"
            with request(url) as f,p.open("xb") as w:
                while block:=f.read(1024**2):
                    n+=len(block)
                    if n>size:raise ValueError("size overrun")
                    md5.update(block);sha.update(block);w.write(block)
            if n!=size or md5.hexdigest()!=expected.lower():raise ValueError("publisher digest mismatch")
            d.update(status="verified",sha256=sha.hexdigest(),csv_members=[])
            if name.lower().endswith(".csv"):
                with p.open("rb") as f:d["csv_members"].append(dict(name=name,**inspect_csv(f)))
            else:
                with zipfile.ZipFile(p) as z:
                    infos=z.infolist()
                    if sum(v.file_size for v in infos)>LIMIT*4:raise ValueError("archive expansion limit")
                    d["members"]=[dict(name=v.filename,size=v.file_size) for v in infos]
                    if z.testzip() is not None:raise ValueError("CRC failure")
                    d["crc_pass"]=True
                    for v in infos:
                        if v.filename.lower().endswith(".csv") and not v.is_dir():
                            with z.open(v) as f:d["csv_members"].append(dict(name=v.filename,**inspect_csv(f)))
        result.append(d)
        print("verified",name,flush=True)
    return dict(status="JIAXING_V3_SOURCE_INVENTORY",doi=DOI,license=meta.get("license"),files=result,
      raw_rows_published=False,model_scored=False,termination_mapping_verified=False,
      prospective_prefix_telemetry_verified=False,scientific_acceptance=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    for enc in ("utf-8-sig","gb18030"):
        test=inspect_csv(io.BytesIO("a,原因\n1,正常\n".encode(enc)))
        assert test["columns"]==["a","原因"] and test["rows"]==1 and test["encoding"]==enc
    z=run()
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2),flush=True)
