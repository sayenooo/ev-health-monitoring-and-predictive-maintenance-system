"""Bounded publisher inventory of McMaster PHEV thermal fault source; no model or admission."""
import collections
import hashlib
import json
import urllib.request
import urllib.parse
from pathlib import PurePosixPath

ROOT="https://borealisdata.ca/api/"
DOI="10.5683/SP3/THZTJC"
def fetch(url,cap):
    req=urllib.request.Request(url,headers={"User-Agent":"HealthCar academic source inventory","Accept-Encoding":"identity"})
    with urllib.request.urlopen(req,timeout=90) as f:
        data=f.read(cap+1)
    if len(data)>cap:raise ValueError("response exceeds cap")
    return data

def main():
    url=ROOT+"datasets/:persistentId/?"+urllib.parse.urlencode({"persistentId":"doi:"+DOI})
    payload=fetch(url,20*1024*1024)
    envelope=json.loads(payload)
    if envelope.get("status")!="OK":raise ValueError("publisher metadata status")
    data=envelope["data"]
    if data.get("persistentUrl","").lower().rstrip("/").split("doi.org/")[-1]!=DOI.lower():
        raise ValueError("publisher DOI mismatch")
    version=data["latestVersion"]
    files=[]
    for f in version["files"]:
        x=f["dataFile"]
        files.append({"id":x["id"],"name":x.get("filename"),"original_filename":x.get("originalFileName"),
           "directory":f.get("directoryLabel"),"bytes":x["filesize"],"checksum":x.get("checksum"),
           "restricted":bool(f.get("restricted",False)),"content_type":x.get("contentType")})
    if not files or len({f["id"] for f in files})!=len(files):raise ValueError("empty/duplicate inventory")
    out={"doi":DOI,"version":[version["versionNumber"],version["versionMinorNumber"]],
        "license":version.get("license"),"metadata_sha256":hashlib.sha256(payload).hexdigest(),
        "file_count":len(files),"declared_bytes":sum(f["bytes"] for f in files),
        "restricted_count":sum(f["restricted"] for f in files),
        "extensions":dict(collections.Counter(PurePosixPath(f["original_filename"] or f["name"] or "").suffix.lower() for f in files)),
        "files":files,"original_payload_acquired":False,"threshold_verified":False,
        "whole_ev_inverter_inlet_compatible":False,"independent_field_validation":False,"model_trained":False}
    print(json.dumps(out,sort_keys=True,allow_nan=False),flush=True)

if __name__=="__main__":
    main()
