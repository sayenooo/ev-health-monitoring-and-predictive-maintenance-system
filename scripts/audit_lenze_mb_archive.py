"""Laboratory source audit, not model evaluation or traction-EV admission."""
import argparse, collections, hashlib, json, pathlib, tempfile, urllib.request, zipfile
import numpy as np
import scipy.io
import io
SIZE=3220660245
MD5="e9e37447032c2d433bba54ada35ac7ce"
URL="https://zenodo.org/records/14762423/files/Data.zip?download=1"
def require(ok,msg):
    if not ok:raise ValueError(msg)
def acquire(p):
    h=hashlib.sha256();m=hashlib.md5();n=0
    req=urllib.request.Request(URL,headers={"User-Agent":"HealthCar academic source audit","Accept-Encoding":"identity"})
    with urllib.request.urlopen(req,timeout=120) as f,p.open("xb") as out:
        while chunk:=f.read(4*1024**2):
            n+=len(chunk);require(n<=SIZE,"oversized payload");h.update(chunk);m.update(chunk);out.write(chunk)
            if n//(256*1024**2)!=(n-len(chunk))//(256*1024**2):print("downloaded_bytes",n,flush=True)
    require(n==SIZE and m.hexdigest()==MD5,"publisher archive identity")
    return h.hexdigest()
def inspect(p,sha):
    with zipfile.ZipFile(p) as z:
        ms=[x for x in z.infolist() if not x.is_dir()]
        require(len(ms)<=100000 and len({x.filename for x in ms})==len(ms),"member inventory")
        exts=collections.Counter(pathlib.PurePosixPath(x.filename).suffix.lower() for x in ms)
        # Deterministic size-selected format samples only; not representative.
        samples=[]
        for ext in sorted(exts):
            if ext not in (".mat",".csv",".txt",".npy",".npz",".h5",".hdf5",".tdms",".dat"):continue
            member=min((x for x in ms if pathlib.PurePosixPath(x.filename).suffix.lower()==ext),key=lambda x:(x.file_size,x.filename))
            if member.file_size>64*1024**2:continue
            raw=z.read(member)
            info=dict(extension=ext,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),crc_verified=True)
            if ext==".mat":
                try:
                    # whosmat inspects array metadata; no model or labels.
                    info["mat_variables"]=[dict(name=k,shape=list(s),dtype=t) for k,s,t in scipy.io.whosmat(io.BytesIO(raw))]
                except Exception as e:info["mat_metadata_error"]=type(e).__name__
            elif ext in (".csv",".txt"):
                info["first_line"]=raw.splitlines()[0][:400].decode("utf-8",errors="replace") if raw else ""
            elif ext==".npy":
                a=np.load(io.BytesIO(raw),allow_pickle=False)
                info["array_shape"]=list(a.shape);info["dtype"]=str(a.dtype)
            samples.append(info)
        return dict(status="LENZE_ARCHIVE_FORMAT_AUDIT",archive_bytes=SIZE,archive_md5=MD5,archive_sha256=sha,publisher_md5_verified=True,member_count=len(ms),member_extensions=dict(exts),total_uncompressed_bytes=sum(x.file_size for x in ms),samples=samples,all_members_crc_verified=False,full_numeric_census=False,physical_motor_identity_verified=False,source_mapping_verified=False,traction_ev_field_source=False,model_scored=False,scientific_acceptance=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=pathlib.Path,required=True);a=p.parse_args()
    with tempfile.TemporaryDirectory() as d:
        path=pathlib.Path(d)/"Data.zip";sha=acquire(path);z=inspect(path,sha)
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
