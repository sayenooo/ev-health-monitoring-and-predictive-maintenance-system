"""Audit pinned public SFU session snapshot without executing publisher code.
No alarm payload, no termination reason inferred from energy or duration.
"""
import argparse,csv,hashlib,io,json,math,collections,urllib.request
from pathlib import Path
REV="1d97623ffe53db86b75c218a8e0e185fb67f57d8"
BLOB="d71e205a68058f3500b745c749daf7afcec1073e"
SIZE=6563112
URL=f"https://raw.githubusercontent.com/sfu-bigdata/EVDataset/{REV}/analysis/Sessions.csv"
def require(ok,msg):
    if not ok:raise ValueError(msg)
def main(out):
    with urllib.request.urlopen(urllib.request.Request(URL,headers={"Accept-Encoding":"identity","User-Agent":"HealthCar academic audit"}),timeout=90) as r:b=r.read(SIZE+1)
    require(len(b)==SIZE,"source size")
    require(hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()==BLOB,"publisher Git blob")
    reader=csv.DictReader(io.StringIO(b.decode("utf-8-sig")));cols=reader.fieldnames
    require(cols and len(set(cols))==len(cols),"header")
    print("HEADER",json.dumps(cols),flush=True)
    norm={k.strip().lower():k for k in cols}
    require({"session_id","station_id","port_no","start_ts","end_ts"}<=set(norm),"required columns")
    counts=collections.Counter();missing=collections.Counter();sessions=set();stations=set();ports=set()
    eligible={m:0 for m in (5,10,15)};intervals=collections.defaultdict(list)
    for row in reader:
        require(None not in row,"malformed row");counts["rows"]+=1
        for k,v in row.items():
            if v is None or not v.strip():missing[k]+=1
        s=row[norm["session_id"]];station=row[norm["station_id"]];port=row[norm["port_no"]]
        if not s or not station or not port:counts["missing_key"]+=1;continue
        if s in sessions:counts["repeated_session_id"]+=1
        sessions.add(s);stations.add(station);ports.add((station,port))
        try:a=float(row[norm["start_ts"]]);z=float(row[norm["end_ts"]])
        except (ValueError,TypeError):counts["unparsed_clock"]+=1;continue
        if not math.isfinite(a) or not math.isfinite(z) or z<=a:counts["invalid_clock_or_duration"]+=1;continue
        counts["valid_positive_duration"]+=1;intervals[(station,port)].append((a,z))
        for m in eligible:eligible[m]+=int(z-a>m*60)
    overlaps=0
    for v in intervals.values():
        last=-math.inf
        for a,z in sorted(v):
            overlaps+=int(a<last);last=max(last,z)
    result=dict(source="SFU-EVP public analysis snapshot",revision=REV,git_blob=BLOB,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),columns=cols,counts=dict(counts),missing=dict(missing),distinct_session_ids=len(sessions),distinct_station_ids=len(stations),distinct_station_port_keys=len(ports),same_port_overlap_instances=overlaps,retrospective_duration_eligible=eligible,alarm_payload_acquired=False,termination_target_available=False,measured_prefix_available=False,physical_identity_attested=False,model_fitted=False,scientific_acceptance=False)
    with out.open("x") as f:json.dump(result,f,indent=2,allow_nan=False)
    print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);main(p.parse_args().output)
