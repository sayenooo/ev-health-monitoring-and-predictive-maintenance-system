"""Public metadata only; no access bypass or data payload download."""
import argparse,json,urllib.request,urllib.parse
from pathlib import Path
BASE="https://data.mendeley.com/public-api/datasets/c7gg94tmvz"
URLS=[BASE+"/files?version=3",BASE+"/files?folder_id=root&version=3",BASE+"/folders?version=3",BASE+"/versions/3",BASE+"/3"]
def run():
    results=[]
    for url in URLS:
        out={"url":url}
        try:
            req=urllib.request.Request(url,headers={"Accept":"application/json","User-Agent":"HealthCar academic source audit"})
            with urllib.request.urlopen(req,timeout=30) as f:
                raw=f.read(8*1024**2+1);out.update(http_status=f.status,content_type=f.headers.get("Content-Type"))
            if len(raw)>8*1024**2:raise ValueError("metadata budget")
            j=json.loads(raw)
            out.update(json_type=type(j).__name__,response_bytes=len(raw))
            if isinstance(j,dict):
                out["top_keys"]=list(j)
                arrays={k:v for k,v in j.items() if isinstance(v,list)}
            elif isinstance(j,list):arrays={"root":j}
            else:arrays={}
            out["arrays"]={}
            for name,arr in arrays.items():
                entries=[]
                for e in arr[:200]:
                    if not isinstance(e,dict):continue
                    c=e.get("content_details") or {}
                    if not isinstance(c,dict):c={}
                    entries.append(dict(name=e.get("filename") or e.get("name"),id=e.get("id"),keys=list(e),size=c.get("size") or e.get("size"),sha256=c.get("sha256_hash"),content_type=c.get("content_type"),type=e.get("type")))
                out["arrays"][name]=dict(count=len(arr),entries=entries)
            out["status"]="JSON_RECEIVED"
        except Exception as e:out.update(status="BLOCKED",error_type=type(e).__name__,http_code=getattr(e,"code",None),reason=str(e)[:200])
        results.append(out)
    return dict(status="AUTOSUN_PUBLIC_API_VARIANTS",results=results,payload_downloaded=False,termination_target_verified=False,scientific_acceptance=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();z=run()
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
