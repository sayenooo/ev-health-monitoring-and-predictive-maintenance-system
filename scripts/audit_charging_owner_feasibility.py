"""Owner-side Charging B feasibility census. Local-only; no model or source authorization."""
import argparse, collections, datetime as dt, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"components/charging/scripts"))
from charging_prefix_features import build_prefix
from charging_prefix_target import target_at_landmark,FLAGS

ROLES=("development","calibration","external")
LANDMARKS=(5,10,15)
def stamp(s):
    if not isinstance(s,str):raise ValueError("clock")
    t=dt.datetime.fromisoformat(s.replace("Z","+00:00"))
    if t.utcoffset() is None:raise ValueError("timezone")
    return t.astimezone(dt.timezone.utc)
def opt(s):return None if s is None else stamp(s)
def key(s):
    if not isinstance(s,str) or not s.strip():raise ValueError("identity")
    return s
def active_at(a,start,issue):
    if not isinstance(a,dict):return False
    try:
        t,r=stamp(a["measured_at"]),stamp(a["received_at"])
        return a.get("active") is True and start<=t<=r<=issue and (issue-t).total_seconds()<=120
    except (ValueError,KeyError,TypeError):return False
def census(rows):
    qc=collections.Counter();groups={k:collections.defaultdict(set) for k in ("network","physical_post","physical_vehicle","session")}
    counts={r:{str(m):collections.Counter() for m in LANDMARKS} for r in ROLES}
    seen=set()
    for row in rows:
        qc["input_rows"]+=1
        try:
            role=row["role"]
            if role not in ROLES:raise ValueError("role")
            net,post,vehicle,sid=(key(row[k]) for k in ("network","physical_post","physical_vehicle","session_id"))
            start=stamp(row["start"]);cutoff=stamp(row["evaluation_cutoff"]);watermark=opt(row.get("complete_through"))
            if cutoff<start:raise ValueError("cutoff")
            # Session id is namespaced by network. Also detect identical physical start across local IDs.
            for k,v in (("network",net),("physical_post",post),("physical_vehicle",vehicle),("session",(post,vehicle,start))):
                groups[k][v].add(role)
            identity=(net,sid)
            if identity in seen:qc["duplicate_session_rows"]+=1;continue
            seen.add(identity)
            samples=[]
            for rd in row["readings"]:
                if rd["session_id"]!=sid:raise ValueError("reading identity")
                samples.append(dict(rd,measured_at=stamp(rd["measured_at"]),received_at=stamp(rd["received_at"])))
            completion=row.get("completion")
            if completion is not None:
                completion=dict(completion,**{k:stamp(completion[k]) for k in ("start","end","reported_at")})
            if not isinstance(row["activity"],dict):raise ValueError("activity")
        except (ValueError,KeyError,TypeError,AttributeError,OverflowError):
            qc["invalid_rows"]+=1;continue
        qc["parsed_rows"]+=1
        for m in LANDMARKS:
            c=counts[role][str(m)];c["sessions"]+=1
            issue=start+dt.timedelta(minutes=m)
            if cutoff<issue:c["cutoff_before_issue"]+=1;continue
            active=active_at(row["activity"].get(str(m)),start,issue)
            try:
                f=build_prefix(sid,start,issue,active,samples)
                y=target_at_landmark(sid,start,issue,active,completion,watermark,cutoff)
            except (ValueError,KeyError,TypeError,OverflowError):
                c["invalid_contract"]+=1;continue
            c["feature_ready" if f["features"] is not None else "feature_unavailable"]+=1
            c["outcome_"+y["status"]]+=1
            if f["features"] is not None and y["status"]=="eligible":
                c["joint_positive" if y["target"]==1 else "joint_negative"]+=1
            else:c["joint_unavailable"]+=1
    overlap={}
    for k,d in groups.items():
        overlap[k+"_external_overlap"]=sum("external" in v and bool(v&{"development","calibration"}) for v in d.values())
        if k=="session":overlap["session_development_calibration_overlap"]=sum({"development","calibration"}<=v for v in d.values())
    return dict(status="OWNER_SIDE_FEASIBILITY_ONLY",qc=qc,counts=counts,role_overlap=overlap,
      actual_permission_verified=False,physical_mapping_verified=False,receipt_semantics_verified=False,
      target_mapping_verified=False,scientific_acceptance=False,model_scored=False,raw_rows_emitted=False)

def fixture(role="development",net="n1",post="p1",vehicle="v1",sid="s1"):
    t=dt.datetime(2025,1,1,tzinfo=dt.timezone.utc)
    def at(m):return (t+dt.timedelta(minutes=m)).isoformat()
    return dict(role=role,network=net,physical_post=post,physical_vehicle=vehicle,session_id=sid,start=at(0),
       evaluation_cutoff=at(60),complete_through=at(60),
       readings=[dict(session_id=sid,measured_at=at(m),received_at=at(m),current_a=10,voltage_v=400,power_kw=4,soc_pct=50) for m in range(1,16,2)],
       activity={str(m):dict(active=True,measured_at=at(m),received_at=at(m)) for m in LANDMARKS},
       completion=dict(session_id=sid,start=at(0),end=at(20),reported_at=at(21),**{k:int(k=="is_EV_fault") for k in FLAGS}))
def self_test():
    a=fixture();b=fixture("external","n2","p2","v2","s2")
    z=census([a,b]);assert all(z["counts"][r]["5"]["joint_positive"]==1 for r in ("development","external"))
    assert not any(z["role_overlap"].values())
    bad=fixture();del bad["readings"][0]["soc_pct"];assert census([bad])["counts"]["development"]["5"]["feature_unavailable"]==1
    bad=fixture();bad["completion"]["reported_at"]="2025-01-01T01:01:00Z";assert census([bad])["counts"]["development"]["5"]["outcome_unknown"]==1
    bad=fixture();bad["activity"]={};assert census([bad])["counts"]["development"]["5"]["outcome_ineligible"]==1
    bad=fixture("external","n1","p1","v1","s2");assert census([a,bad])["role_overlap"]["network_external_overlap"]==1
    assert census([a,a])["qc"]["duplicate_session_rows"]==1
    assert not z["scientific_acceptance"] and not z["model_scored"]
    return dict(status="OWNER_SIDE_SYNTHETIC_GUARDS",passed=8,real_payload_read=False,scientific_acceptance=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--input",type=Path);p.add_argument("--self-test",action="store_true");p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    if a.self_test==bool(a.input):p.error("choose exactly one: --self-test or --input")
    if a.self_test:z=self_test()
    else:
        with a.input.open(encoding="utf-8") as f:z=census(json.loads(line) for line in f if line.strip())
    with a.output.open("x",encoding="utf-8") as f:json.dump(z,f,indent=2,allow_nan=False)
    print("RECEIPT_JSON="+json.dumps(z,separators=(",",":")),flush=True)
