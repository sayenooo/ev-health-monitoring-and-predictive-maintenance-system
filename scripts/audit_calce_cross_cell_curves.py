"""Audit exact measured trace reuse; not proof of physical cell identity.
No target-based matching, no label or model evaluation, no data modification.
"""
import argparse
from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path
import zipfile
import numpy as np
import pandas as pd
from audit_calce_full_chronology import PINS
from audit_calce_primary_capacity import sha_file,MAX_WORKBOOK,MAX_TOTAL
from audit_calce_duplicate_content import read_table,table_digest

COLUMNS=["Cycle_Index","Step_Index","Test_Time(s)","Current(A)","Voltage(V)"]

def require(ok,msg):
    if not ok:raise ValueError(msg)

def trace(g):
    # Original row order, no sorting or rounding. Relative time only;
    # retain measured I/V. Exclude absolute timestamp and cycle index.
    a=g[["Test_Time(s)","Current(A)","Voltage(V)"]].to_numpy(float)
    if len(a)<2 or not np.isfinite(a).all() or np.any(np.diff(a[:,0])<=0) or a[:,1].mean()>=0:return None
    a[:,0]-=a[0,0]
    a[a==0]=0.0
    return np.ascontiguousarray(a,dtype="<f8").tobytes()

def audit(directory):
    table_groups=defaultdict(list);curves=defaultdict(list);blocks=defaultdict(list)
    qc=Counter();cell_counts={}
    for cell,(pin,expected) in PINS.items():
        p=directory/f"CS2_{cell}.zip"
        require(sha_file(p)==pin,"archive pin mismatch")
        c=Counter()
        with zipfile.ZipFile(p) as z:
            ms=[m for m in z.infolist() if not m.is_dir() and Path(m.filename).suffix.lower() in (".xls",".xlsx")]
            require(len(ms)==expected and len({m.filename for m in ms})==expected,"workbook inventory")
            require(all(m.file_size<=MAX_WORKBOOK for m in ms) and sum(m.file_size for m in ms)<=MAX_TOTAL,"archive budget")
            for m in sorted(ms,key=lambda m:m.filename):
                d,_=read_table(z,m)
                table_groups[table_digest(d)].append((cell,m.filename))
                c["workbooks"]+=1;c["rows"]+=len(d)
                require(set(COLUMNS)<=set(d.columns),"missing columns")
                x=d[COLUMNS].apply(pd.to_numeric,errors="coerce")
                for cycle,g in x.groupby("Cycle_Index",sort=True):
                    c["local_cycles"]+=1
                    a=trace(g[g.Step_Index==7])
                    if a is None:c["unsupported_curves"]+=1;continue
                    c["supported_curves"]+=1
                    key=(cell,m.filename,int(cycle))
                    digest=hashlib.sha256(a).digest()
                    curves[digest].append(key)
                    # Exact 32-sample overlapping blocks with stride 16.
                    # Relative time reanchored per block; not exhaustive all offsets.
                    v=np.frombuffer(a,dtype="<f8").reshape(-1,3)
                    for start in range(0,len(v)-31,16):
                        u=v[start:start+32].copy();u[:,0]-=u[0,0];u[u==0]=0
                        if np.ptp(u[:,2])<0.001 or np.ptp(u[:,0])<=0:continue
                        h=hashlib.sha256(u.tobytes()).digest()
                        blocks[h].append(key)
                        c["eligible_blocks"]+=1
        cell_counts[str(cell)]=dict(c);qc.update(c)
        print("audited_cell",cell,dict(c),flush=True)
    def groups_index(mapping):
        groups=[v for v in mapping.values() if len(set(v))>1]
        cross=[v for v in groups if len({k[0] for k in v})>1]
        within=[v for v in groups if len({k[0] for k in v})==1]
        return dict(repeated_digest_groups=len(groups),cross_cell_digest_groups=len(cross),
             within_cell_digest_groups=len(within),cross_cell_distinct_records=len({k for v in cross for k in v}))
    whole=groups_index(table_groups);full=groups_index(curves);partial=groups_index(blocks)
    require(qc["workbooks"]==152 and qc["rows"]==1767528,"global inventory")
    return dict(status="CALCE_EXACT_TRACE_REUSE_SCREEN",cell_counts=cell_counts,totals=dict(qc),
      whole_parsed_table=whole,full_discharge_trace=full,partial_32_sample_blocks=partial,
      partial_block_stride=16,hash_match_only=True,nonzero_voltage_span_floor_v=.001,
      all_offset_partial_search=False,physical_identity_adjudicated=False,
      historical_data_modified=False,model_scored=False,scientific_acceptance=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--archives",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();z=audit(a.archives)
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
