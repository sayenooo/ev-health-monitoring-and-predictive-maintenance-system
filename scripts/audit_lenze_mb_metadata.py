"""Publisher metadata and workbook inventory only; lab bridge, no model evaluation."""
import argparse, hashlib, io, json, urllib.request
from pathlib import Path
import openpyxl

BASE="https://zenodo.org/api/records/14762423"
PINS={"Meta_Data.xlsx":"5394bf733f35ad1405f58b832433be05","Quick_Start_Script.ipynb":"045dc28467b60f032485942471b595d4"}
def get(url,limit):
    with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"HealthCar academic source audit"}),timeout=90) as f:data=f.read(limit+1)
    if len(data)>limit:raise ValueError("size limit")
    return data
def run():
    j=json.loads(get(BASE,8*1024**2))
    if int(j["id"])!=14762423:raise ValueError("record")
    files={x["key"]:x for x in j["files"]}
    small={}
    for name,pin in PINS.items():
        f=files[name];n=f["size"]
        if n>2*1024**2 or f["checksum"]!="md5:"+pin:raise ValueError("publisher metadata changed")
        raw=get(f["links"]["self"],n)
        if len(raw)!=n or hashlib.md5(raw).hexdigest()!=pin:raise ValueError("file identity")
        small[name]=raw
    w=openpyxl.load_workbook(io.BytesIO(small["Meta_Data.xlsx"]),read_only=True,data_only=True)
    sheets=[]
    for s in w:
        rows=list(s.values)
        # Inventory only, no row-level values or labels disclosed.
        header=next((row for row in rows if any(v is not None for v in row)),())
        sheets.append(dict(sheet=s.title,rows=len(rows),columns=s.max_column,first_nonempty_row=[str(v) if v is not None else None for v in header]))
    notebook=json.loads(small["Quick_Start_Script.ipynb"])
    return dict(status="LENZE_LAB_BRIDGE_METADATA_AUDIT",record=j["id"],license=j["metadata"].get("license"),
        access_right=j["metadata"].get("access_right"),files=[dict(name=k,size=v["size"],checksum=v["checksum"]) for k,v in files.items()],
        verified_small_files=[dict(name=k,bytes=len(v),sha256=hashlib.sha256(v).hexdigest()) for k,v in small.items()],
        workbook_sheets=sheets,notebook_cells=len(notebook["cells"]),notebook_executed=False,
        signal_payload_downloaded=False,traction_ev_field_source=False,physical_independence_verified=False,model_scored=False,scientific_acceptance=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();z=run()
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
