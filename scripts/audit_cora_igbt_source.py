"""Download exact public CORA v1.1 DUT payloads privately and inventory MAT structure."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import urllib.request
import h5py
from scipy.io import whosmat

URL="https://dataverse.csuc.cat/api/access/datafile/"
FILES={
 "DUT1.mat":(449961,118924316,"560033ed560ec6de17e9d19954173832"),
 "DUT2.mat":(449966,98840161,"2e8011c8793682d8e36bf6e3c9194f7f"),
 "DUT3.mat":(449963,83111305,"35765272d0ab3f0078e4ce375791212e"),
 "Readme.txt":(450091,10036,"6f7b617d1eeaf53d1aaf790f014113f9")
}
def fetch(path,spec):
    file_id,size,expected=spec
    md5=hashlib.md5();sha=hashlib.sha256();n=0
    req=urllib.request.Request(URL+str(file_id),headers={"User-Agent":"HealthCar academic source audit"})
    with urllib.request.urlopen(req,timeout=120) as src,path.open("xb") as out:
        while True:
            block=src.read(1024*1024)
            if not block:break
            n+=len(block)
            if n>size:raise ValueError("publisher size exceeded")
            out.write(block);md5.update(block);sha.update(block)
    if n!=size or md5.hexdigest()!=expected:raise ValueError("publisher identity mismatch")
    return dict(file_id=file_id,bytes=n,md5=md5.hexdigest(),sha256=sha.hexdigest())
def inventory(path):
    if h5py.is_hdf5(path):
        rows=[]
        with h5py.File(path,"r") as f:
            def visit(name,obj):
                if len(rows)>=50000:raise ValueError("MAT object budget exceeded")
                if isinstance(obj,h5py.Dataset):
                    if obj.is_virtual or obj.external:raise ValueError("external MAT dataset")
                    if not name.startswith("#refs#/"):
                        rows.append(dict(name=name,shape=list(obj.shape),dtype=str(obj.dtype)))
            f.visititems(visit)
        return dict(format="MATLAB HDF5",variables=rows)
    return dict(format="MATLAB classic",variables=[dict(name=n,shape=list(s),matlab_class=t) for n,s,t in whosmat(path)])
def run(output):
    files={}
    with tempfile.TemporaryDirectory(prefix="cora-igbt-") as tmp:
        for name,spec in FILES.items():
            p=Path(tmp)/name;z=fetch(p,spec)
            if name.endswith(".mat"):z.update(inventory(p))
            else:z["readme_lines"]=len(p.read_text(encoding="utf-8",errors="replace").splitlines())
            files[name]=z
            print(name,"verified",z["bytes"],flush=True)
            p.unlink()
    z=dict(status="CORA_IGBT_RAW_INVENTORY",doi="10.34810/data3204",publisher_version="1.1",files=files,device_files=3,
           publisher_checksums_match=True,raw_values_scored=False,physical_object_identity_verified=False,
           model_trained=False,whole_ev_inverter_validation=False,scientific_acceptance=False,raw_records_published=False)
    with output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
