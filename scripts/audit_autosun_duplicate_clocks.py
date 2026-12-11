"""Autosun duplicate-clock sensitivity; no modification of publisher data.
Only identical non-ID payloads may collapse in the sensitivity arm.
Conflicting same-clock payloads exclude the entire transaction from that arm.
Never infer a termination event, receipt timestamp, or independent physical ID.
"""
import argparse,collections,hashlib,json,tempfile,zipfile
from pathlib import Path
import openpyxl
from audit_autosun_prefix_feasibility import FILES,EXPECTED,SIGNALS,LANDMARKS,require,download,clock,finite

def classify(groups):
    counts=collections.Counter();prefixes={str(m):dict(strict_usable=0,strict_label_one=0,sensitivity_usable=0,sensitivity_label_one=0) for m in LANDMARKS}
    for g in groups.values():
        counts["transactions"]+=1
        if g["duplicates"]:counts["duplicate_clock_transactions"]+=1
        if g["conflict"]:counts["conflicting_payload_transactions"]+=1
        if g["core_conflict"]:counts["conflicting_core_signal_transactions"]+=1
        if g["duplicates"] and not g["conflict"]:counts["identical_payload_duplicate_only_transactions"]+=1
        if g["invalid"] or len(g["starts"])!=1 or g["labels"] not in ({0},{1}):continue
        if g["conflict"]:continue
        counts["sensitivity_clean_transactions"]+=1
        if not g["duplicates"]:counts["strict_clean_transactions"]+=1
        times=sorted(g["samples"])
        if not times:continue
        for m in LANDMARKS:
            if times[-1]<m*60:continue
            ts=[t for t in times if t<=m*60 and g["samples"][t][2]]
            if len(ts)<3 or ts[0]>120 or m*60-ts[-1]>120 or max(b-a for a,b in zip(ts,ts[1:]))>120:continue
            r=prefixes[str(m)]
            r["sensitivity_usable"]+=1;r["sensitivity_label_one"]+=int(g["labels"]=={1})
            if not g["duplicates"]:
                r["strict_usable"]+=1;r["strict_label_one"]+=int(g["labels"]=={1})
    for r in prefixes.values():
        r["additional_prefixes"]=r["sensitivity_usable"]-r["strict_usable"]
        r["additional_label_one"]=r["sensitivity_label_one"]-r["strict_label_one"]
    return dict(counts),prefixes

def main(out):
    with tempfile.TemporaryDirectory(prefix="autosun-duplicate-") as tmp:
        p=Path(tmp)/"processed_data.xlsx";download(p.name,p)
        with zipfile.ZipFile(p) as z:require(z.testzip() is None,"CRC")
        wb=openpyxl.load_workbook(p,read_only=True,data_only=True)
        groups={};rows=0;counts=collections.Counter()
        for ws in wb:
            it=ws.values;header=[str(v).strip() for v in next(it)]
            require(len(header)==16 and set(header)==EXPECTED,"schema")
            idx={k:i for i,k in enumerate(header)}
            payload_columns=sorted(EXPECTED-{"id","transaction_id","class_judge","begin_time","end_time"})
            for row in it:
                rows+=1
                get=lambda k:row[idx[k]]
                require(get("transaction_id") is not None and get("class_judge") is not None,"missing identity")
                key=(str(get("class_judge")),str(get("transaction_id")))
                g=groups.setdefault(key,dict(starts=set(),labels=set(),invalid=False,duplicates=0,conflict=False,core_conflict=False,samples={}))
                lab=get("label");g["labels"].add(int(lab) if lab in (0,1,"0","1") else "invalid")
                start=clock(get("begin_time"));stamp=clock(get("end_time"))
                if start is None or stamp is None:g["invalid"]=True;continue
                g["starts"].add(start)
                try:t=(stamp-start).total_seconds()
                except TypeError:g["invalid"]=True;continue
                if t<0:g["invalid"]=True;continue
                payload=tuple(get(k) for k in payload_columns)
                core=tuple(get(k) for k in SIGNALS)
                valid=all(finite(v) for v in core)
                old=g["samples"].get(t)
                if old is not None:
                    g["duplicates"]+=1;counts["repeated_clock_row_instances"]+=1
                    if old[0]==payload:counts["same_payload_as_first_instances"]+=1
                    else:g["conflict"]=True;counts["different_payload_from_first_instances"]+=1
                    if old[1]!=core:g["core_conflict"]=True;counts["different_core_from_first_instances"]+=1
                else:g["samples"][t]=(payload,core,valid)
            print("SHEET_COMPLETE",ws.title,rows,flush=True)
        wb.close()
        require(rows==1556000 and len(groups)==31449,"publisher inventory")
        result,prefixes=classify(groups)
        require(result["duplicate_clock_transactions"]==6534 and result["strict_clean_transactions"]==24914,"strict cohort parity")
        require([prefixes[str(m)]["strict_usable"] for m in LANDMARKS]==[20455,19470,18481],"strict prefix parity")
        receipt=dict(source="Autosun v3 duplicate-clock sensitivity",source_sha256=FILES[p.name][2],rows=rows,transactions=len(groups),
            row_counts=dict(counts),transaction_counts=result,prefixes=prefixes,
            sensitivity_rule="collapse only same-clock records with identical all non-ID payload values, single begin clock; exclude whole transaction on conflicting values",
            original_cohort_changed=False,physical_identity_verified=False,technical_termination_available=False,
            actual_receipt_clock_available=False,model_fitted=False,scientific_acceptance=False)
        with out.open("x") as f:json.dump(receipt,f,indent=2,allow_nan=False)
        print(json.dumps(receipt,indent=2,allow_nan=False),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);main(p.parse_args().output)
