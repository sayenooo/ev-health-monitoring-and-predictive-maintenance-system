"""Metadata only. No signal/label downloads, model fitting or source admission."""
import json
import urllib.request
from pathlib import Path
import argparse
RECORDS=(22311390,22659642,22808711)
def run():
    results=[]
    for rid in RECORDS:
        url=f"https://zenodo.org/api/records/{rid}"
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"HealthCar academic source audit","Accept":"application/json"}),timeout=60) as f:
                raw=f.read(8*1024**2+1)
            if len(raw)>8*1024**2:raise ValueError("metadata too large")
            j=json.loads(raw)
            if int(j["id"])!=rid:raise ValueError("record ID mismatch")
            m=j["metadata"]
            files=[dict(key=x["key"],size=x["size"],checksum=x.get("checksum")) for x in j.get("files",[])]
            results.append(dict(record=rid,status="METADATA_ACQUIRED",title=m.get("title"),doi=m.get("doi"),version=m.get("version"),license=m.get("license"),access_right=m.get("access_right"),files=files,total_bytes=sum(x["size"] for x in files)))
        except Exception as exc:
            results.append(dict(record=rid,status="METADATA_BLOCKED",error_type=type(exc).__name__,http_code=getattr(exc,"code",None)))
    return dict(status="EOL_SOURCE_METADATA_SCREEN",records=results,payload_downloaded=False,component_fault_outcomes_verified=False,physical_independence_verified=False,model_scored=False,scientific_acceptance=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    z=run()
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
