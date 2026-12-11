"""Publisher-pinned, aggregate-only CORA structural/clock QC; no fitting."""
import argparse
import json
from pathlib import Path
import tempfile
import numpy as np
from scipy.io import loadmat
from audit_cora_igbt_source import FILES, fetch

SHA={
 "DUT1":"f0695cf3aa02e9fde5d61107d88c6e48477de74501dd62a90a6903abbe60153a",
 "DUT2":"a004d0e4c70042208c3cc917964fd0525b12a4badb26bd981f264c825e507c93",
 "DUT3":"9009919ccce679a686a4ef50ec51a570555f052a3fedc83002556702570c426f"
}
FIELDS={"Electric":("E_time","Ic","Vce","Pce"),"Thermal":("T_time","Tj","Tc","Tamb","Rth_jc")}
def vector(x):
    a=np.asarray(x)
    if a.ndim>2 or (a.ndim==2 and min(a.shape)!=1) or a.dtype.kind not in "fiu":
        raise ValueError("expected real numeric vector")
    return a.reshape(-1)
def describe(a):
    n=len(a);ok=np.isfinite(a);v=a[ok]
    return dict(n=n,finite=int(ok.sum()),nan=int(np.isnan(a).sum()),infinite=int(np.isinf(a).sum()),
                minimum=float(v.min()) if len(v) else None,maximum=float(v.max()) if len(v) else None)
def clock(a):
    z=describe(a)
    if len(a)<2 or z["finite"]!=len(a):raise ValueError("invalid source clock")
    d=np.diff(a.astype(np.float64))
    pos=d[d>0]
    z.update(start_s=float(a[0]),end_s=float(a[-1]),duration_s=float(a[-1]-a[0]),
             reversals=int((d<0).sum()),equal_steps=int((d==0).sum()),
             median_positive_step_s=float(np.median(pos)) if len(pos) else None,
             max_positive_step_s=float(pos.max()) if len(pos) else None)
    return z
def audit(path,device):
    raw=loadmat(path,simplify_cells=True,variable_names=[device],verify_compressed_data_integrity=True)[device]
    result={}
    for group,names in FIELDS.items():
        d=raw[group]
        arrays={n:vector(d[n]) for n in names}
        result[group]={"clock":clock(arrays[names[0]]),
          "fields":{n:describe(a) for n,a in arrays.items()},
          "all_fields_aligned":len({len(a) for a in arrays.values()})==1,
          "extra_fields":sorted(set(d)-set(names))}
    return result
def main(device,output):
    with tempfile.TemporaryDirectory(prefix="cora-signals-") as tmp:
        p=Path(tmp)/(device+".mat")
        pin=fetch(p,FILES[p.name])
        if pin["sha256"]!=SHA[device]:raise ValueError("historical SHA-256 mismatch")
        z=dict(status="CORA_SIGNAL_QC",device=device,source=pin,groups=audit(p,device),
               modified_device=(device=="DUT2"),derived_fields=["Pce","Rth_jc"],
               independent_identity_adjudicated=False,endpoint_verified=False,
               no_training=True,whole_ev_inverter_validation=False,scientific_acceptance=False)
    with output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--device",choices=sorted(SHA),required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();main(a.device,a.output)
