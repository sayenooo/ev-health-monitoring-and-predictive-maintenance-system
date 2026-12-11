"""Verify QAS release-local label coverage; emit aggregate counts, never IDs or per-vehicle labels.

No telemetry, pickle deserialization, model scoring or threshold selection. Public class totals
were disclosed previously. Label membership is not proof of physical identity or event timing.
"""
import argparse
from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path,PurePosixPath
import urllib.request
import zipfile
import xlrd
from audit_cao_candidate_archive_inventory import RECORD,PINS,UA,RangeReader

def canonical_id(value):
    if isinstance(value,(int,float)) and not isinstance(value,bool) and int(value)==value:
        return str(int(value))
    if isinstance(value,str) and value.strip():
        return value.strip()
    raise ValueError("malformed release-local ID")

def label_coverage(data,groups):
    book=xlrd.open_workbook(file_contents=data,on_demand=True)
    try:
        if not 1<=book.nsheets<=20:raise ValueError("unexpected sheet count")
        sheets=[book.sheet_by_index(i) for i in range(book.nsheets)]
        nonempty=[sh for sh in sheets if any(sh.cell_type(i,j) not in (xlrd.XL_CELL_EMPTY,xlrd.XL_CELL_BLANK) for i in range(sh.nrows) for j in range(sh.ncols))]
        if len(nonempty)!=1:raise ValueError("ambiguous populated worksheets")
        sh=nonempty[0]
        if sh.nrows>10000 or sh.ncols!=2:raise ValueError("unexpected workbook dimensions")
        labels={}
        header_rows=0
        for i in range(sh.nrows):
            key=canonical_id(sh.cell_value(i,0)); value=sh.cell_value(i,1)
            if i==0 and key not in groups and isinstance(value,str) and value.strip().lower() in ("label","labels","fault","fault label","fault_label","class","status","health","health status","health_status","target","fault status","fault_status"):
                header_rows=1
                continue
            if isinstance(value,str) and value.strip() in ("0","1"):value=int(value.strip())
            if type(value) not in (int,float) or value not in (0,1):
                # Do not print private IDs or arbitrary workbook cell text.
                raise ValueError(f"nonbinary label type={type(value).__name__}, row={i}, blank={value==''}")
            if key in labels:raise ValueError("duplicate label ID")
            labels[key]=int(value)
        known=set(groups)
        if set(labels)!=known:raise ValueError("workbook and folder ID sets differ")
        return dict(workbook_sheets=book.nsheets,populated_sheets=len(nonempty),workbook_rows=sh.nrows,recognized_header_rows=header_rows,workbook_columns=sh.ncols,unique_release_ids=len(known),
                    matched_release_ids=len(labels),unknown_or_unmatched=0,
                    aggregate_class_counts=dict(Counter(str(x) for x in labels.values())))
    finally:
        book.release_resources()

def run(output):
    with urllib.request.urlopen(urllib.request.Request(RECORD,headers=UA),timeout=60) as res:
        data=res.read(4*1024*1024+1)
    if len(data)>4*1024*1024:raise ValueError("metadata budget")
    rec=json.loads(data)
    if rec["id"]!=10656500:raise ValueError("record identity")
    files={f["key"]:f for f in rec["files"]}
    groups=set();data=None;archive_totals=[]
    for name in sorted(k for k in PINS if k.startswith("QAS_")):
        f=files[name]
        if f["checksum"]!="md5:"+PINS[name]:raise ValueError("publisher pin changed")
        reader=RangeReader("https://zenodo.org/records/10656500/files/"+name+"?download=1",f["size"])
        with zipfile.ZipFile(reader) as z:
            local=defaultdict(set)
            for m in z.infolist():
                if m.is_dir():continue
                p=PurePosixPath(m.filename)
                if p.name in {"vin_1.pkl","vin_2.pkl","vin_3.pkl"}:
                    if len(p.parts)<2:raise ValueError("missing group")
                    key=canonical_id(p.parts[-2])
                    if p.name in local[key]:raise ValueError("duplicate block")
                    local[key].add(p.name)
                elif p.name.lower()=="labels.xls":
                    if name!="QAS_5.zip" or data is not None or m.file_size>2*1024*1024:raise ValueError("unexpected workbook")
                    data=z.read(m)  # ZIP member CRC checked; no pickle opened
                else:raise ValueError("unexpected archive file")
            if any(len(v)!=3 for v in local.values()) or groups.intersection(local):raise ValueError("incomplete or duplicate groups")
            groups.update(local);archive_totals.append(dict(archive=name,release_groups=len(local),range_bytes=reader.downloaded))
    if data is None or len(groups)!=393:raise ValueError("expected QAS inventory mismatch")
    result=label_coverage(data,groups)
    z=dict(status="QAS_LABEL_COVERAGE_VERIFIED",archive_totals=archive_totals,workbook_sha256=hashlib.sha256(data).hexdigest(),
           workbook_member_crc_verified=True,**result,individual_labels_disclosed=False,telemetry_read=False,
           full_archive_digest_verified=False,physical_identity_verified=False,fault_time_verified=False,
           model_scored=False,independent_cohort_admitted=False)
    with output.open("x") as out:json.dump(z,out,indent=2,allow_nan=False)
    print(json.dumps(z,indent=2,allow_nan=False),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
