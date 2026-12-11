"""Known positive case QC, not independent model evaluation. Aggregate only."""
import argparse
import hashlib
import http.cookiejar
import json
from pathlib import Path
import re
import tempfile
import urllib.request
import zipfile

import numpy as np
import pyarrow as pa
import pyarrow.feather as feather

from audit_public_battery_fault_payloads import download,TUM_SIZE,TUM_SHA
from probe_public_battery_fault_sources import SHARE,UA

MANIFEST="m1765567/checksums.sha512"
MANIFEST_SHA="caabe43d8fac6b9933a865c2bdf9b10a51af324be63fca06c379874a56fc7c22"
def stats(x):
    x=np.asarray(x,dtype=np.float64)
    v=x[np.isfinite(x)]
    return dict(total=int(x.size),finite=int(v.size),missing_or_nonfinite=int(x.size-v.size),
        minimum=float(v.min()) if v.size else None,median=float(np.median(v)) if v.size else None,
        maximum=float(v.max()) if v.size else None)
def analyze(t):
    cells=sorted((n for n in t.column_names if re.fullmatch(r"cell_voltage_\d+",n,re.I)),key=lambda n:int(n.rsplit("_",1)[1]))
    temps=sorted(n for n in t.column_names if re.search("temp",n,re.I))
    if len(cells)!=108 or len(temps)!=20 or t.num_rows!=69408:raise ValueError("pinned schema changed")
    def numeric(n):
        return np.asarray(t[n].to_numpy(),dtype=np.float64)
    a=np.column_stack([numeric(n) for n in cells]);T=np.column_stack([numeric(n) for n in temps])
    U,I,S,clock=(numeric(n) for n in ("U","I","SOC","time_s"))
    valid=np.isfinite(a).all(axis=1);thermal=np.isfinite(T).all(axis=1)
    d=np.diff(clock)
    if not np.isfinite(clock).all():raise ValueError("nonfinite elapsed clock")
    pos=d[d>0]
    mean=a[valid].mean(axis=1)
    spread=np.ptp(a[valid],axis=1)
    compare=valid & np.isfinite(U)
    physically_plausible=valid & (a>=2.0).all(axis=1) & (a<=4.5).all(axis=1)
    full=physically_plausible & thermal & np.isfinite(U) & np.isfinite(I) & np.isfinite(S) & (S>=0) & (S<=100)
    return dict(rows=t.num_rows,cell_channels=len(cells),temperature_named_columns=temps,
       signals={n:stats(x) for n,x in [("U_pack",U),("I",I),("SOC",S),("time_s",clock),("cell_voltage",a),("temperature_named_values",T)]},
       clock=dict(duration_s=float(clock[-1]-clock[0]),reversed_steps=int((d<0).sum()),duplicate_steps=int((d==0).sum()),
           positive_step_median_s=float(np.median(pos)) if len(pos) else None,max_step_s=float(pos.max()) if len(pos) else None),
       complete_cell_rows=int(valid.sum()),complete_temperature_named_rows=int(thermal.sum()),
       descriptive_plausible_cell_rows=int(physically_plausible.sum()),complete_numeric_candidate_rows=int(full.sum()),
       mean_cell_voltage=stats(mean),cell_spread_voltage=stats(spread),
       pack_minus_cell_sum_voltage=stats(U[compare]-a[compare].sum(axis=1)),
       thermal_named_semantics_verified=False,external_model_input_contract_verified=False)
def run(output):
    opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    with opener.open(urllib.request.Request(SHARE,headers=UA),timeout=60) as src:
        if len(src.read(2*1024*1024+1))>2*1024*1024:raise ValueError("landing page budget")
    with tempfile.TemporaryDirectory(prefix="tum-defect-") as tmp:
        p=Path(tmp)/"source.zip"
        pin=download(opener,SHARE+"/download",p,TUM_SIZE,TUM_SHA,"sha256",dynamic_container=True)
        with zipfile.ZipFile(p) as z:
            if z.getinfo(MANIFEST).file_size>100000:raise ValueError("manifest size")
            m=z.read(MANIFEST)
            if hashlib.sha256(m).hexdigest()!=MANIFEST_SHA:raise ValueError("pinned publisher manifest mismatch")
            candidates=[x for x in z.infolist() if x.filename.endswith(".feather") and "cell_defect" in x.filename.lower()]
            if len(candidates)!=1 or candidates[0].file_size>512*1024**2:raise ValueError("defect file ambiguity")
            member=candidates[0]
            matches=[]
            for line in m.decode("utf-8-sig").splitlines():
                if not line.strip():continue
                h,n=line.split(maxsplit=1);n=n.lstrip("*").replace("\\","/").removeprefix("./")
                if n==member.filename or "m1765567/"+n==member.filename:matches.append(h.lower())
            if len(matches)!=1:raise ValueError("defect hash missing or ambiguous")
            data=z.read(member)
            if hashlib.sha512(data).hexdigest()!=matches[0]:raise ValueError("defect bytes mismatch")
            table=feather.read_table(pa.BufferReader(data))
            result=analyze(table)
        receipt=dict(status="TUM_DEFECT_RECORDING_QC",source=pin,manifest_sha256=MANIFEST_SHA,
           defect_member_sha512=matches[0],qc=result,known_positive_case=True,model_scored=False,
           physical_identity_verified=False,fault_onset_verified=False,independent_cohort_admitted=False)
    with output.open("x") as f:json.dump(receipt,f,indent=2,allow_nan=False)
    print(json.dumps(receipt,indent=2,allow_nan=False),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
