"""Synthetic-only OCPP 1.6 lifecycle parser. No source access or scientific admission."""
import argparse, collections, datetime as dt, json, math
from pathlib import Path

def utc(s):
    if not isinstance(s,str):raise ValueError("timestamp")
    t=dt.datetime.fromisoformat(s.replace("Z","+00:00"))
    if t.tzinfo is None:raise ValueError("timezone required")
    return t.astimezone(dt.timezone.utc)
def integer(v):
    if type(v) is not int or v<0:raise ValueError("integer")
    return v
def reason_family(v):
    if v=="PowerLoss":return "technical_candidate_unmapped"
    if v in ("Local","Remote","EVDisconnected","UnlockCommand","DeAuthorized"):return "competing_candidate_unmapped"
    if v in ("EmergencyStop","HardReset","SoftReset","Reboot","Other"):return "ambiguous"
    return "missing_or_unknown"
def parse(lines, *, synthetic_session_sink=None):
    """Input one capture only. Never links across captures; optional internal synthetic session sink."""
    qc=collections.Counter(); calls={}; replies={}; bad_chargers=set()
    for line in lines:
        qc["lines"]+=1
        try:
            charger,sep,raw=line.partition(" : ")
            if not sep or not charger.strip():raise ValueError("envelope")
            msg=json.loads(raw)
            if not isinstance(msg,list) or len(msg)<2 or not isinstance(msg[1],str) or not msg[1]:raise ValueError("message")
            key=(charger,msg[1])
            if msg[0]==2 and len(msg)==4 and isinstance(msg[2],str) and isinstance(msg[3],dict):
                target=calls;value=(msg[2],msg[3])
            elif msg[0]==3 and len(msg)==3 and isinstance(msg[2],dict):
                target=replies;value=(3,msg[2])
            elif msg[0]==4 and len(msg)==5 and isinstance(msg[4],dict):
                target=replies;value=(4,msg[4])
            else:raise ValueError("shape")
            if key in target:
                if target[key]!=value:
                    bad_chargers.add(charger);qc["conflicting_message_ids"]+=1
                else:qc["identical_message_repeats"]+=1
            else:target[key]=value
        except (ValueError,TypeError,AttributeError):
            qc["malformed_lines"]+=1
            # Without reliable framing, capture-wide eligibility cannot be asserted.
    starts=collections.defaultdict(list);stops=collections.defaultdict(list);meters=collections.defaultdict(list)
    for (charger,mid),(action,p) in calls.items():
        if charger in bad_chargers:continue
        reply=replies.get((charger,mid))
        try:
            if action=="StartTransaction":
                if not reply or reply[0]!=3:qc["unpaired_start"]+=1;continue
                q=reply[1]
                if q.get("idTagInfo",{}).get("status")!="Accepted":qc["start_not_accepted"]+=1;continue
                k=(charger,integer(q["transactionId"]))
                c=integer(p["connectorId"])
                if c==0:raise ValueError("invalid connector")
                starts[k].append((utc(p["timestamp"]),c))
            elif action=="StopTransaction":
                k=(charger,integer(p["transactionId"]))
                stops[k].append((utc(p["timestamp"]),p.get("reason"),bool(reply and reply[0]==3)))
            elif action=="MeterValues":
                if "transactionId" not in p:qc["unlinked_meter_calls"]+=1;continue
                k=(charger,integer(p["transactionId"]))
                c=integer(p["connectorId"])
                if not isinstance(p["meterValue"],list):raise ValueError("meter array")
                for v in p["meterValue"]:
                    ts=utc(v["timestamp"])
                    if not isinstance(v["sampledValue"],list):raise ValueError("samples")
                    sig={};conflict=False
                    for sample in v["sampledValue"]:
                        # Deliberately narrow: explicit unit, no phase, Raw outlet values.
                        name=sample.get("measurand");unit=sample.get("unit")
                        if (name,unit) not in (("Current.Import","A"),("Voltage","V"),("Power.Active.Import","W"),("Power.Active.Import","kW")):continue
                        if sample.get("phase") or sample.get("format","Raw")!="Raw" or sample.get("location")!="Outlet":continue
                        x=float(sample["value"])
                        if not math.isfinite(x):raise ValueError("nonfinite")
                        if unit=="kW":x*=1000
                        if name in sig and sig[name]!=x:conflict=True
                        sig[name]=x
                    meters[k].append((ts,c,tuple(sorted(sig.items())),conflict,mid))
        except (ValueError,TypeError,KeyError,AttributeError,OverflowError):
            qc["invalid_relevant_calls"]+=1;bad_chargers.add(charger)
    categories=collections.Counter()
    landmarks={str(m):collections.Counter() for m in (5,10,15)}
    for key in set(starts)|set(stops)|set(meters):
        qc["transaction_keys"]+=1
        if key[0] in bad_chargers:qc["quarantined_keys"]+=1;continue
        a,b,v=starts[key],stops[key],meters[key]
        if len(a)>1 or len(b)>1:qc["ambiguous_reuse"]+=1;continue
        if not a or not b:qc["incomplete_lifecycle"]+=1;continue
        start,c=a[0];end,reason,ack=b[0]
        if end<=start or not ack:qc["invalid_or_unacked_end"]+=1;continue
        if any(cc!=c or ts<start or ts>end for ts,cc,_,_,_ in v):qc["inconsistent_meter_link"]+=1;continue
        qc["complete_recorded_lifecycle"]+=1
        fam=reason_family(reason);categories[fam]+=1
        if synthetic_session_sink is not None:
            synthetic_session_sink.append(dict(charger=key[0],transaction=key[1],connector=c,start=start,end=end,reason=reason,samples=tuple(v)))
        seconds=(end-start).total_seconds()
        for m,d in landmarks.items():
            issue=int(m)*60
            if seconds<=issue:d["ended_at_or_before_landmark"]+=1;continue
            d["recorded_end_after_landmark"]+=1
            if seconds<=1800:d["end_by_30_"+fam]+=1
            else:d["recorded_end_after_30"]+=1
            p={}
            invalid=False
            for ts,_,sig,conf,_ in v:
                t=(ts-start).total_seconds()
                if t>issue:continue
                if conf or (t in p and p[t]!=sig):invalid=True
                p[t]=sig
            if invalid:d["conflicting_prefix"]+=1;continue
            if any(len(sig)!=3 for sig in p.values()):d["incomplete_channels"]+=1;continue
            tt=sorted(p)
            if len(tt)<3:d["fewer_than_three"]+=1;continue
            if issue-tt[-1]>120 or any(y-x>120 for x,y in zip(tt,tt[1:])):d["gap_or_stale"]+=1;continue
            d["sample_clock_candidate"]+=1
    return dict(qc=dict(qc),reason_families=dict(categories),landmarks={k:dict(v) for k,v in landmarks.items()},
      capture_quality_clear=not(qc["malformed_lines"] or qc["invalid_relevant_calls"] or bad_chargers),
      receipt_clock_verified=False,physical_identity_verified=False,target_mapping_verified=False,scientific_acceptance=False)

def fixture(charger="A",tid=1,reason="PowerLoss",stop=True,ack=True):
    def line(m):return charger+" : "+json.dumps(m)
    def t(m):return f"2025-01-01T00:{m:02d}:00Z"
    out=[line([2,"start","StartTransaction",{"connectorId":1,"timestamp":t(0)}]),
         line([3,"start",{"transactionId":tid,"idTagInfo":{"status":"Accepted"}}])]
    for m in (1,3,5,7,9,11,13,15,17):
        sample=[dict(measurand=k,unit=u,value=x,location="Outlet") for k,u,x in
                (("Current.Import","A","10"),("Voltage","V","400"),("Power.Active.Import","kW","4"))]
        out.append(line([2,"m"+str(m),"MeterValues",{"transactionId":tid,"connectorId":1,"meterValue":[{"timestamp":t(m),"sampledValue":sample}]}]))
    if stop:
        p={"transactionId":tid,"timestamp":t(20)}
        if reason is not None:p["reason"]=reason
        out.append(line([2,"stop","StopTransaction",p]))
        if ack:out.append(line([3,"stop",{}]))
    return out

def self_test():
    checks=[]
    def check(name,cond):
        if not cond:raise AssertionError(name)
        checks.append(name)
    a=fixture();r=parse(a)
    check("complete_lifecycle",r["qc"]["complete_recorded_lifecycle"]==1)
    check("all_three_prefixes",all(r["landmarks"][str(m)]["sample_clock_candidate"]==1 for m in (5,10,15)))
    check("same_id_different_charger",parse(a+fixture("B"))["qc"]["complete_recorded_lifecycle"]==2)
    check("missing_stop",parse(fixture(stop=False))["qc"]["incomplete_lifecycle"]==1)
    check("unacked_stop",parse(fixture(ack=False))["qc"]["invalid_or_unacked_end"]==1)
    check("unknown_reason_not_control",parse(fixture(reason=None))["reason_families"]["missing_or_unknown"]==1)
    check("competing_reason",parse(fixture(reason="Local"))["reason_families"]["competing_candidate_unmapped"]==1)
    check("duplicate_exact_message",parse(a+[a[2]])["qc"]["identical_message_repeats"]==1)
    check("conflicting_message",parse(a+[a[2].replace('"10"','"12"')])["qc"]["conflicting_message_ids"]==1)
    check("future_sample_not_prefix",parse(a+[a[10].replace('"m17"','"future"').replace('"10"','"12"')])["landmarks"]["5"]["sample_clock_candidate"]==1)
    check("same_clock_conflict",parse(a+[a[2].replace('"m1"','"dup"').replace('"10"','"12"')])["landmarks"]["5"]["conflicting_prefix"]==1)
    check("wrong_connector",parse([a[2].replace('"connectorId": 1','"connectorId": 2')]+a[:2]+a[3:])["qc"]["inconsistent_meter_link"]==1)
    check("reused_transaction",parse(a+[a[0].replace('"start"','"start2"'),a[1].replace('"start"','"start2"')])["qc"]["ambiguous_reuse"]==1)
    check("malformed_quarantine",not parse(a+["broken"])["capture_quality_clear"])
    check("emergency_stop_not_technical",parse(fixture(reason="EmergencyStop"))["reason_families"]["ambiguous"]==1)
    check("no_receipt_claim",not r["receipt_clock_verified"] and not r["scientific_acceptance"])
    return dict(status="OCPP_SYNTHETIC_GUARDS",passed=len(checks),checks=checks,real_payload_read=False,
        real_sessions_scored=0,scientific_acceptance=False)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    z=self_test()
    with a.output.open("x") as f:json.dump(z,f,indent=2)
    print("RECEIPT_JSON="+json.dumps(z,separators=(",",":")),flush=True)
