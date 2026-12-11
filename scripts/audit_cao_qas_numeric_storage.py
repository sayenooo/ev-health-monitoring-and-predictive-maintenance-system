"""One pinned QAS tensor; static pickle parsing, no object deserialization."""
import argparse
import hashlib
import io
import json
from pathlib import Path,PurePosixPath
import pickletools
import struct
import urllib.request
import zipfile
import numpy as np
from audit_cao_candidate_archive_inventory import RECORD,PINS,UA
from probe_cao_qas_full_tensor import ChunkReader

PIN="0393e2f3aab9302de638d560ecf399e562f46716e4e773b8faa2cf79d14e270c"
ROWS,COLS=7548,225

def extract(raw):
    if hashlib.sha256(raw).hexdigest()!=PIN:raise ValueError("pinned tensor changed")
    stream=io.BytesIO(raw)
    ops=list(pickletools.genops(stream))
    if stream.tell()!=len(raw):raise ValueError("trailing pickle bytes")
    blobs=[arg for op,arg,_ in ops if op.name=="BINBYTES"]
    if len(blobs)!=1 or len(blobs[0])!=13586656:raise ValueError("embedded storage shape")
    s=io.BytesIO(blobs[0])
    headers=[list(pickletools.genops(s)) for _ in range(5)]
    globals_=[arg for op,arg,_ in headers[3] if op.name=="GLOBAL"]
    if globals_!=["torch DoubleStorage"]:raise ValueError("storage dtype mismatch")
    if not any(op.name=="BININT" and arg==ROWS*COLS for op,arg,_ in headers[3]):raise ValueError("storage count mismatch")
    if s.tell()!=248:raise ValueError("storage header length")
    count=struct.unpack("<q",s.read(8))[0]
    payload=s.read()
    if count!=ROWS*COLS or len(payload)!=count*8:raise ValueError("storage length mismatch")
    return np.frombuffer(payload,dtype="<f8").reshape(ROWS,COLS)

def stat(x):
    x=np.asarray(x);v=x[np.isfinite(x)]
    return dict(total=int(x.size),finite=int(v.size),minimum=float(v.min()) if v.size else None,median=float(np.median(v)) if v.size else None,maximum=float(v.max()) if v.size else None)

def qc(a):
    # Candidate semantics from published curator layout, not authenticated sensor mapping.
    cells=a[:,2:112];derived=a[:,112:222];temp,soc,current=a[:,-3:].T
    complete=np.isfinite(cells).all(axis=1)
    plausible=complete & (cells>=2).all(axis=1)&(cells<=4.5).all(axis=1)
    current_valid=np.isfinite(current)&(current>-900)&(np.abs(current)<=1000)
    soc_valid=np.isfinite(soc)&(soc>=0)&(soc<=1)
    temp_valid=np.isfinite(temp)&(temp>=-40)&(temp<=150)&(~np.isin(temp,[-1004.8,-1000,-999,65535]))
    usable=plausible&current_valid&soc_valid&temp_valid
    return dict(rows=len(a),columns=a.shape[1],candidate_voltage_positions=110,
        signal_stats=dict(cell_voltages=stat(cells),temperature_scalar=stat(temp),soc_fraction=stat(soc),native_current=stat(current)),
        complete_voltage_rows=int(complete.sum()),plausible_voltage_rows=int(plausible.sum()),
        current_valid_rows=int(current_valid.sum()),soc_valid_rows=int(soc_valid.sum()),
        temperature_scalar_valid_rows=int(temp_valid.sum()),joint_candidate_rows=int(usable.sum()),
        candidate_cell_spread=stat(np.ptp(cells[plausible],axis=1)),
        excluded_model_derived_columns=112,derived_values_nonfinite=int((~np.isfinite(derived)).sum()),
        original_clock_available=False,temperature_extrema_available=False,
        mapping_independently_verified=False)

def run(output):
    with urllib.request.urlopen(urllib.request.Request(RECORD,headers=UA),timeout=60) as s:
        raw=s.read(4*1024*1024+1)
    if len(raw)>4*1024*1024:raise ValueError("metadata budget")
    rec=json.loads(raw)
    if str(rec["id"])!="10656500":raise ValueError("record")
    name="QAS_5.zip";f=next(x for x in rec["files"] if x["key"]==name)
    if f["checksum"]!="md5:"+PINS[name]:raise ValueError("source pin")
    reader=ChunkReader("https://zenodo.org/records/10656500/files/"+name+"?download=1",f["size"])
    with zipfile.ZipFile(reader) as z:
        candidates=[m for m in z.infolist() if PurePosixPath(m.filename).name=="vin_2.pkl"]
        m=min(candidates,key=lambda x:(x.file_size,hashlib.sha256(x.filename.encode()).digest()))
        if m.file_size!=13586816 or m.compress_size>24*1024*1024:raise ValueError("sample changed")
        raw=z.read(m)
    a=extract(raw)
    result=dict(status="QAS_PINNED_NUMERIC_STORAGE_QC",member_sha256=PIN,member_crc_verified=True,
        dtype="little-endian float64",range_bytes=reader.downloaded,qc=qc(a),
        labels_opened=False,pickle_executed=False,physical_independence_verified=False,
        nc2023_overlap_tested=False,model_scored=False)
    with output.open("x") as f:json.dump(result,f,indent=2,allow_nan=False)
    print(json.dumps(result,indent=2,allow_nan=False),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
