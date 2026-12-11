"""Verify aggregate Cao label coverage and acquire blinded QAS telemetry members.

Never deserialize pickles, print individual outcomes, or select samples using outcomes.
ZIP member CRC and SHA-256 are checked; whole archive MD5 is not checked.
"""
import argparse, hashlib, json, urllib.request, zipfile
from pathlib import Path,PurePosixPath
from collections import Counter
import xlrd
from audit_cao_remote_inventory import RemoteZip,RECORD,NAMES

def norm(v):
    s=str(v).strip()
    if s.endswith(".0") and s[:-2].isdigit():s=s[:-2]
    if not s.isdigit():raise ValueError("unexpected identifier format")
    return s

def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);p.add_argument("--samples",action="store_true");a=p.parse_args()
    with urllib.request.urlopen(f"https://zenodo.org/api/records/{RECORD}",timeout=45) as r:meta=json.load(r)
    entries={x["key"]:x for x in meta["files"]}
    expected=json.loads((Path(__file__).resolve().parents[1]/"reports/p01_cao_remote_inventory_20261211.json").read_text())["result"]["archives"]
    for e in expected:
        now=entries[e["name"]]
        if int(now["size"])!=e["publisher_size"] or now["checksum"]!=e["publisher_checksum"]:raise ValueError("publisher metadata changed")
    folders={k:set() for k in ("DTI","GIS","QAS")}; labels={};samples=[];total=0
    for name in NAMES:
        entry=entries[name];brand=name.split("_")[0].split(".")[0]
        stream=RemoteZip(entry["links"]["self"],int(entry["size"]),budget=64*1024**2)
        with zipfile.ZipFile(stream) as z:
            groups={}
            for info in z.infolist():
                path=PurePosixPath(info.filename)
                if path.is_absolute() or ".." in path.parts:raise ValueError("unsafe path")
                if path.name in ("vin_1.pkl","vin_2.pkl","vin_3.pkl"):
                    ident=norm(path.parent.name)
                    g=groups.setdefault(ident,{})
                    if path.name in g:raise ValueError("duplicate member")
                    g[path.name]=info
            if folders[brand]&set(groups):raise ValueError("duplicate folder id within brand")
            folders[brand].update(groups)
            if any(len(g)!=3 for g in groups.values()):raise ValueError("incomplete triplet")
            # Predefined label-blind sample selection: smallest complete triplet by compressed size.
            if brand=="QAS" and a.samples:
                ident,g=min(groups.items(),key=lambda x:(sum(i.compress_size for i in x[1].values()),int(x[0])))
                if sum(i.file_size for i in g.values())>128*1024**2 or sum(i.compress_size for i in g.values())>60*1024**2:
                    samples.append(dict(archive=name,status="SKIPPED_BUDGET",compressed_bytes=sum(i.compress_size for i in g.values()),uncompressed_bytes=sum(i.file_size for i in g.values())))
                    g={}
                members=[]
                for key,info in sorted(g.items()):
                    h=hashlib.sha256();n=0
                    with z.open(info) as f:
                        while block:=f.read(1024*1024):h.update(block);n+=len(block)
                    if n!=info.file_size:raise ValueError("member size mismatch")
                    members.append(dict(file=key,bytes=n,sha256=h.hexdigest(),zip_crc_verified=True))
                if members:samples.append(dict(archive=name,status="VERIFIED",members=members,selection="minimum total compressed triplet size; no labels used"))
            sheets=[x for x in z.infolist() if PurePosixPath(x.filename).name.lower()=="labels.xls"]
            if sheets:
                if len(sheets)!=1 or brand in labels or sheets[0].file_size>1024**2:raise ValueError("unexpected label sheet")
                raw=z.read(sheets[0])
                book=xlrd.open_workbook(file_contents=raw,on_demand=True)
                # The published curator reads the first worksheet, not a one-sheet workbook.
                # Inventory every worksheet, but require exact folder coverage for the first.
                if book.nsheets<1:raise ValueError("missing workbook sheet")
                sheet_inventory=[]
                for si in range(book.nsheets):
                    ws=book.sheet_by_index(si)
                    nonempty=sum(any(str(v).strip() for v in ws.row_values(ri)) for ri in range(ws.nrows))
                    sheet_inventory.append(dict(index=si,rows=ws.nrows,columns=ws.ncols,nonempty_rows=nonempty))
                sheet=book.sheet_by_index(0);mapping={};skipped_header=0;blank_rows=0
                if sheet.ncols<2:raise ValueError("missing label columns")
                for i in range(sheet.nrows):
                    v,y=sheet.row_values(i)[:2]
                    if v=="" and y=="":
                        blank_rows+=1;continue
                    # Permit exactly one first-row textual header, never discard a binary outcome.
                    if i==0 and isinstance(v,str) and isinstance(y,str) and v.strip() and y.strip() and not v.strip().isdigit() and y.strip() not in ("0","1","0.0","1.0"):
                        skipped_header=1;continue
                    try:
                        ident=norm(v)
                    except ValueError:
                        raise ValueError(f"{brand}: nonnumeric identifier at row {i+1}; cell types {type(v).__name__}/{type(y).__name__}") from None
                    if ident in mapping or y not in (0,1):raise ValueError(f"{brand}: invalid or repeated binary label at row {i+1}")
                    mapping[ident]=int(y)
                labels[brand]=(mapping,hashlib.sha256(raw).hexdigest(),sheet_inventory,skipped_header,blank_rows)
                book.release_resources()
        total+=stream.downloaded
    summary={}
    for brand,ids in folders.items():
        if brand not in labels:
            summary[brand]=dict(folders=len(ids),labelled=0,unlabelled=len(ids));continue
        m,h,sheet_inventory,skipped_header,blank_rows=labels[brand]
        counts=Counter(m.values())
        summary[brand]=dict(folders=len(ids),labelled=len(m),label0=counts[0],label1=counts[1],missing_labels=len(ids-set(m)),orphan_labels=len(set(m)-ids),label_member_sha256=h,workbook_sheets=sheet_inventory,label_sheet_index=0,header_rows_skipped=skipped_header,blank_rows=blank_rows)
        if set(m)!=ids:raise ValueError("label-folder mismatch")
    d=dict(record=RECORD,aggregate_label_inventory=summary,sample_acquisition_requested=a.samples,blinded_samples=samples,range_bytes_retrieved=total,
      individual_outcomes_processed_in_runner=True,individual_outcomes_disclosed=False,labels_used_for_selection=False,
      raw_members_retained=False,whole_archive_md5_verified=False,pickle_deserialized=False,
      outcome_dates_verified=False,physical_identity_adjudicated=False,field_cohort_admitted=False,model_scored=False)
    a.output.write_text(json.dumps(d,indent=2)+"\n");print(json.dumps(d,indent=2),flush=True)
if __name__=="__main__":main()
