"""Retrospective Jiaxing outcome census; no prospective predictors or model fitting."""
import argparse, collections, csv, datetime as dt, hashlib, io, json, zipfile
from pathlib import Path
from audit_jiaxing_charging_source import request

FILE=52886138
SIZE=14901412
MD5="d2f43f19a3cfd5d364f97225e5f5d3ab"
SHA="a97a1e13c0ab0b1dc5533266290b7fe557a563c28db3b53afc9f240f4d369181"
FLAGS=("is_full_charge","is_user_stop","is_nonsystem_fault","is_system_issue","is_EV_fault","is_other_fault")
def flag(s):
    s=s.strip().lower()
    if s in ("1","1.0","true"):return 1
    if s in ("0","0.0","false"):return 0
    raise ValueError("invalid flag")
def stamp(s):
    s=s.strip()
    try:return dt.datetime.fromisoformat(s)
    except ValueError:pass
    for fmt in ("%Y/%m/%d %H:%M:%S","%Y/%m/%d %H:%M","%Y-%m-%d %H:%M","%Y/%m/%d %H:%M:%S.%f"):
        try:return dt.datetime.strptime(s,fmt)
        except ValueError:pass
    raise ValueError("invalid timestamp")
def family(bits, abnormal):
    if sum(bits)!=1 or abnormal!=int(any(bits[2:])):return "inconsistent"
    return FLAGS[bits.index(1)]
def window(seconds,m):
    if seconds<=m*60:return "ended_at_or_before_landmark"
    if seconds>1800:return "observed_end_after_30"
    return "end_after_landmark_by_30"
def self_test():
    assert window(300,5)=="ended_at_or_before_landmark"
    assert window(1800,5)=="end_after_landmark_by_30"
    assert window(1801,15)=="observed_end_after_30"
    assert family([0,0,1,0,0,0],1)=="is_nonsystem_fault"
    assert family([0,1,0,0,0,0],0)=="is_user_stop"
    assert family([0,1,1,0,0,0],1)=="inconsistent"
    assert family([0,0,1,0,0,0],0)=="inconsistent"
    assert (stamp("2020/01/01 01:30:00")-stamp("2020-01-01 01:00:00")).total_seconds()==1800
def audit():
    with request(f"https://api.figshare.com/v2/file/download/{FILE}") as f:raw=f.read(SIZE+1)
    if len(raw)!=SIZE or hashlib.md5(raw).hexdigest()!=MD5 or hashlib.sha256(raw).hexdigest()!=SHA:raise ValueError("pinned payload mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if z.testzip() is not None:raise ValueError("CRC failure")
        with z.open("Dataset/Charging_Data.csv") as f:
            reader=csv.DictReader(io.TextIOWrapper(f,encoding="gb18030",errors="strict",newline=""),strict=True)
            if not set(FLAGS+("is_abnormal","end_cause","Start Time","End Time"))<=set(reader.fieldnames):raise ValueError("schema")
            qc=collections.Counter(); causes=collections.Counter();families=collections.Counter();cause_families=collections.defaultdict(collections.Counter)
            landmarks={str(m):collections.defaultdict(collections.Counter) for m in (5,10,15)}
            for row in reader:
                qc["rows"]+=1
                cause=row["end_cause"].strip()
                causes[cause]+=1
                try:bits=[flag(row[k]) for k in FLAGS];a=flag(row["is_abnormal"]);fam=family(bits,a)
                except ValueError:fam="invalid_flags"
                families[fam]+=1;cause_families[cause][fam]+=1
                try:
                    start,end=stamp(row["Start Time"]),stamp(row["End Time"])
                    sec=(end-start).total_seconds()
                    if sec<0:raise ValueError("negative duration")
                except (ValueError,TypeError):
                    qc["invalid_clock"]+=1;continue
                qc["valid_clock"]+=1;qc["zero_duration"]+=int(sec==0)
                for m,d in landmarks.items():d[window(sec,int(m))][fam]+=1
    if qc["rows"]!=441077:raise ValueError("unexpected row count")
    for d in landmarks.values():
        if sum(sum(c.values()) for c in d.values())!=qc["valid_clock"]:raise ValueError("landmark reconciliation")
    return dict(status="JIAXING_RECORDED_OUTCOME_LANDMARK_CENSUS",source_sha256=SHA,qc=qc,recorded_causes=causes,publisher_flag_families=families,cause_family_crosswalk=cause_families,landmarks=landmarks,
      endpoint="recorded session End Time, not verified physical fault onset",
      landmark_rule="strictly after landmark and at or before minute 30",
      other_fault_policy="kept separate; may include user operation and manufacturer-defined faults",
      retrospective_completed_session_selection=True,healthcar_target_mapping_verified=False,
      activity_at_landmark_verified=False,receipt_clock_verified=False,prospective_prefix_telemetry_verified=False,
      independent_network_verified=False,model_scored=False,scientific_acceptance=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();self_test();z=audit()
    with a.output.open("x") as f:json.dump(z,f,indent=2,ensure_ascii=False,allow_nan=False)
    print(json.dumps(z,indent=2,ensure_ascii=False),flush=True)
