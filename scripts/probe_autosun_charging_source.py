"""Metadata-only admission probe. Never substitutes battery labels for termination."""
import argparse
import json
from pathlib import Path
import urllib.request

URL="https://data.mendeley.com/public-api/datasets/c7gg94tmvz/files?version=3"
def run():
    try:
        req=urllib.request.Request(URL,headers={"Accept":"application/json","User-Agent":"HealthCar academic source audit"})
        with urllib.request.urlopen(req,timeout=60) as f:
            raw=f.read(8*1024**2+1)
        if len(raw)>8*1024**2:raise ValueError("metadata budget")
        x=json.loads(raw)
        if isinstance(x,dict):x=x.get("files")
        if not isinstance(x,list):raise ValueError("unexpected file list")
        files=[]
        for z in x:
            if not isinstance(z,dict):raise ValueError("unexpected file entry")
            c=z.get("content_details") or {}
            files.append(dict(name=z.get("filename") or z.get("name"),id=z.get("id"),size=c.get("size") or z.get("size"),sha256=c.get("sha256_hash"),content_type=c.get("content_type")))
        return dict(status="AUTOSUN_V3_METADATA_ACQUIRED",files=files,source_url=URL)
    except Exception as e:
        return dict(status="AUTOSUN_V3_METADATA_BLOCKED",error_type=type(e).__name__,http_code=getattr(e,"code",None),source_url=URL)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    z=run();z.update(payload_downloaded=False,termination_target_verified=False,report_clocks_verified=False,physical_network_independence_verified=False,model_scored=False,scientific_acceptance=False)
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
