"""Capped Crossref discovery, separate from initial rapid map. Metadata only."""
import argparse, csv, hashlib, json, time, urllib.parse, urllib.request
from pathlib import Path
QUERIES={"battery":"electric vehicle battery fault diagnosis anomaly detection remaining useful life","motor":"electric vehicle traction motor bearing condition monitoring fault diagnosis measured signals","inverter":"electric vehicle traction inverter IGBT degradation prognostics condition monitoring","thermal":"electric vehicle battery coolant temperature prediction anomaly detection real driving","charging":"electric vehicle charging station session fault diagnosis termination monitoring"}
ROWS=15
FILTER="from-pub-date:2010-01-01,until-pub-date:2026-12-11"
def get(url):
    req=urllib.request.Request(url,headers={"User-Agent":"HealthCarAcademicEvidenceMap/1.0 (bounded metadata search; GitHub Actions)","Accept":"application/json"})
    for i in range(3):
        try:
            with urllib.request.urlopen(req,timeout=40) as f:return f.read()
        except Exception:
            if i==2:raise
            time.sleep(2**i)
def main(out):
    out.mkdir(exist_ok=False)
    batches=[];records=[]
    for domain,q in QUERIES.items():
        args={"query.bibliographic":q,"filter":FILTER,"rows":ROWS,"select":"DOI,title,type,published,container-title","sort":"score","order":"desc"}
        url="https://api.crossref.org/works?"+urllib.parse.urlencode(args)
        raw=get(url);(out/(domain+".json")).write_bytes(raw)
        msg=json.loads(raw)["message"];items=msg["items"]
        assert len(items)<=ROWS
        batches.append(dict(domain=domain,query=q,url=url,reported_total=msg["total-results"],captured=len(items),response_sha256=hashlib.sha256(raw).hexdigest()))
        for rank,x in enumerate(items,1):
            doi=x.get("DOI","").strip().lower();title=" ".join(x.get("title",[]))
            assert doi and title
            records.append(dict(domain=domain,rank=rank,doi=doi,title=title,type=x.get("type"),published=x.get("published"),journal=" ".join(x.get("container-title",[]))))
        time.sleep(1)
    groups={}
    for x in records:
        groups.setdefault(x["doi"],[]).append(x)
    unique=[dict(doi=k,title=v[0]["title"],type=v[0]["type"],published=v[0]["published"],journal=v[0]["journal"],query_domains=sorted({x["domain"] for x in v}),occurrences=len(v),screening="PENDING") for k,v in groups.items()]
    receipt=dict(status="CAPPED_METADATA_ACQUISITION",batches=batches,captured=len(records),unique_doi=len(unique),duplicate_occurrences=len(records)-len(unique),unique_records=unique,screening_complete=False,full_text_assessed=0,original_map_combined=False,systematic_review_complete=False)
    (out/"receipt.json").write_text(json.dumps(receipt,indent=2,ensure_ascii=False))
    print("RECEIPT_JSON="+json.dumps(receipt,separators=(",",":"),ensure_ascii=False),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);main(p.parse_args().output)
