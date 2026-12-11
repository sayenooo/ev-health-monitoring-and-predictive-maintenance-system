"""Bounded public article metadata and supplementary-document provenance screen."""
import hashlib,io,json,re,urllib.request,urllib.parse,urllib.error,zipfile
from html.parser import HTMLParser
from xml.etree import ElementTree as ET

DOI="10.1038/s41598-026-83391-9"
ARTICLE="https://www.nature.com/articles/s41598-026-83391-9"
ALLOWED=("nature.com","springer.com","springernature.com","springernature.io","springerstatic.com","crossref.org","ebi.ac.uk")
PAT=re.compile(r"EVBattery|Zhang|Cao|Figshare|Mendeley|Zenodo|dataset|corpus|data availability|vehicle|10\.\d{4,9}/",re.I)
def permitted(url):
    p=urllib.parse.urlsplit(url)
    return p.scheme=="https" and any(p.hostname==h or (p.hostname or "").endswith("."+h) for h in ALLOWED)
class Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if not permitted(newurl):raise ValueError("unapproved redirect")
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def fetch(url,cap):
    if not permitted(url):raise ValueError("unapproved origin")
    req=urllib.request.Request(url,headers={"User-Agent":"HealthCar academic public source inventory","Accept-Encoding":"identity"})
    with urllib.request.build_opener(Redirect()).open(req,timeout=45) as f:
        data=f.read(cap+1)
        if len(data)>cap:raise ValueError("size cap")
        return data,f.geturl(),f.headers.get("Content-Type")
class Links(HTMLParser):
    def __init__(self):
        super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        if tag=="a":
            h=dict(attrs).get("href")
            if h:self.links.append(h)
def digest(data):return hashlib.sha256(data).hexdigest()
def main():
    out={"doi":DOI,"metadata":{},"article":{},"supplements":[],"raw_telemetry_acquired":False,
         "independent_cohort_admitted":False,"scientific_acceptance":False}
    for name,url in (("crossref","https://api.crossref.org/works/"+DOI),
        ("europe_pmc","https://www.ebi.ac.uk/europepmc/webservices/rest/search?"+urllib.parse.urlencode({"query":"DOI:"+DOI,"format":"json"}))):
        try:
            data,actual,ctype=fetch(url,4*1024**2);obj=json.loads(data)
            if name=="crossref":
                m=obj["message"]
                if m["DOI"].lower()!=DOI:raise ValueError("DOI mismatch")
                out["metadata"][name]={"sha256":digest(data),"title":m.get("title"),"published":m.get("published"),
                    "links":m.get("link",[]),"relations":m.get("relation",{}),
                    "dataset_reference_candidates":[{"doi":r.get("DOI"),"article_title":r.get("article-title"),"unstructured":str(r.get("unstructured",""))[:400]} for r in m.get("reference",[]) if PAT.search(str(r))][:80]}
            else:
                out["metadata"][name]={"sha256":digest(data),"hit_count":obj.get("hitCount"),"records":[{k:r.get(k) for k in ("id","source","pmcid","doi","title","isOpenAccess","hasSuppl")} for r in obj.get("resultList",{}).get("result",[])][:5]}
        except Exception as e:out["metadata"][name]={"error":type(e).__name__,"detail":str(e)[:300]}
    try:
        data,actual,ctype=fetch(ARTICLE,12*1024**2)
        parser=Links();parser.feed(data.decode("utf-8",errors="replace"))
        urls=sorted(set(urllib.parse.urljoin(actual,h) for h in parser.links if re.search(r"\.docx(?:$|[?#])",h,re.I)))
        urls=[u for u in urls if permitted(u)][:4]
        out["article"]={"sha256":digest(data),"bytes":len(data),"supplement_urls":urls}
        for url in urls:
            try:
                blob,actual,ctype=fetch(url,16*1024**2)
                with zipfile.ZipFile(io.BytesIO(blob)) as z:
                    infos=z.infolist()
                    if len(infos)>1000 or sum(i.file_size for i in infos)>64*1024**2:raise ValueError("DOCX expansion cap")
                    if z.testzip() is not None:raise ValueError("DOCX CRC")
                    xml=z.read("word/document.xml")
                    if len(xml)>8*1024**2 or b"<!DOCTYPE" in xml.upper() or b"<!ENTITY" in xml.upper():raise ValueError("XML guard")
                    root=ET.fromstring(xml)
                    ns="{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
                    paras=["".join(t.text or "" for t in p.iter(ns+"t")) for p in root.iter(ns+"p")]
                    # Only citation identifiers and bounded keyword context; do not reproduce document.
                    candidates=[]
                    for i,p in enumerate(paras):
                        if PAT.search(p):
                            doi_matches=re.findall(r"10\.\d{4,9}/[^\s<>\]\)]+",p)
                            tokens=sorted(set(m.group(0).lower() for m in PAT.finditer(p)))
                            candidates.append({"paragraph_index":i,"matched_terms":tokens,"doi_candidates":doi_matches})
                    out["supplements"].append({"url":actual,"bytes":len(blob),"sha256":digest(blob),"paragraph_count":len(paras),"candidate_paragraphs":candidates[:200]})
            except Exception as e:out["supplements"].append({"url":url,"error":type(e).__name__,"detail":str(e)[:300]})
    except Exception as e:out["article"]={"error":type(e).__name__,"detail":str(e)[:300]}
    print(json.dumps(out,sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":
    main()
