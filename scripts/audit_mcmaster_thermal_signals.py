"""McMaster publisher-pinned MAT numerical schema and measured-temperature clock census."""
import hashlib
import io
import json
import zipfile
import numpy as np
from scipy.io import whosmat, loadmat
from audit_mcmaster_thermal_source import ROOT, DOI, fetch
from audit_mcmaster_thermal_archive import PINS

PIN=885719
ARCHIVE_SHA="74885cc1c90f0f8e49b15ad317b59037826418c5f32defaa8bb3527e44cb67e1"
FIELDS=("CellTemp_R","Current_Smooth","Power_ah","SOC_R2","Temptime","Voltages_R2","Temp_Est")
def require(ok,msg):
    if not ok:raise ValueError(msg)
def describe(a):
    a=np.asarray(a)
    out={"shape":list(a.shape),"dtype":str(a.dtype),"elements":int(a.size)}
    if a.dtype.kind in "biuf":
        finite=np.isfinite(a)
        out["finite"]=int(finite.sum())
        out["nonfinite"]=int(a.size-finite.sum())
        if finite.any():
            vals=a[finite]
            out["min"]=float(vals.min());out["max"]=float(vals.max())
    return out
def clock(a):
    a=np.asarray(a)
    if a.dtype.kind not in "iuf" or a.ndim>2 or (a.ndim==2 and min(a.shape)!=1):
        return {"usable_vector":False}
    t=a.reshape(-1).astype(float)
    if len(t)<2 or not np.isfinite(t).all():
        return {"usable_vector":False}
    d=np.diff(t)
    return {"usable_vector":True,"n":len(t),"first":float(t[0]),"last":float(t[-1]),
            "duration_seconds":float(t[-1]-t[0]),"nonpositive_deltas":int((d<=0).sum()),
            "median_delta_seconds":float(np.median(d)),"min_delta_seconds":float(d.min()),
            "max_delta_seconds":float(d.max())}
def main():
    name,size,md5=PINS[PIN]
    payload=fetch(ROOT+"access/datafile/"+str(PIN)+"?format=original",size)
    require(len(payload)==size and hashlib.md5(payload).hexdigest()==md5 and hashlib.sha256(payload).hexdigest()==ARCHIVE_SHA,"archive pin")
    rows=[]
    with zipfile.ZipFile(io.BytesIO(payload)) as z:
        require(z.testzip() is None,"CRC")
        members=[i for i in z.infolist() if not i.is_dir()]
        require(len(members)==14 and all(i.filename.endswith(".mat") for i in members),"inventory parity")
        for member in members:
            require(member.file_size<=64*1024**2,"member size cap")
            data=z.read(member)
            inventory=whosmat(io.BytesIO(data))
            names=[v[0] for v in inventory]
            require(len(names)==len(set(names)),"duplicate MAT variable")
            selected=[v for v in FIELDS if v in names]
            arrays=loadmat(io.BytesIO(data),variable_names=selected,verify_compressed_data_integrity=True)
            stats={k:describe(arrays[k]) for k in selected}
            timing=clock(arrays["Temptime"]) if "Temptime" in selected else {"usable_vector":False}
            align={}
            if timing["usable_vector"]:
                for k in selected:
                    if k!="Temptime":
                        align[k]=[i for i,n in enumerate(arrays[k].shape) if n==timing["n"]]
            rows.append({"member":member.filename,"sha256":hashlib.sha256(data).hexdigest(),
                "variables":[{"name":n,"shape":list(s),"mat_class":c} for n,s,c in inventory],
                "selected_fields":stats,"missing_fields":sorted(set(FIELDS)-set(selected)),
                "clock":timing,"matching_clock_axes":align})
            print("MEMBER_COMPLETE",member.filename,flush=True)
    out={"doi":DOI,"archive_sha256":ARCHIVE_SHA,"member_count":len(rows),"members":rows,
        "measured_temperature_elements":sum(r["selected_fields"].get("CellTemp_R",{}).get("elements",0) for r in rows),
        "measured_temperature_finite":sum(r["selected_fields"].get("CellTemp_R",{}).get("finite",0) for r in rows),
        "usable_clock_vectors":sum(r["clock"]["usable_vector"] for r in rows),
        "strict_increasing_clock_vectors":sum(r["clock"]["usable_vector"] and r["clock"]["nonpositive_deltas"]==0 for r in rows),
        "readme_doi_discrepancy":"README cites 10.5683/SP3/UYPYDJ; archive acquired under 10.5683/SP3/THZTJC; identity equivalence not established",
        "fault_onset_verified":False,"physical_unit_independence_verified":False,"oem_threshold_verified":False,
        "model_trained":False,"raw_data_published":False,"matlab_code_executed":False}
    print(json.dumps(out,sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":
    main()
