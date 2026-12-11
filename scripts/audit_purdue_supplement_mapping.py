"""Targeted context check of pinned publisher supplement; not a new telemetry cohort."""
import io,json,re,zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from audit_purdue_cross_corpus_metadata import fetch,digest,DOI,ARTICLE

def main():
    prior=json.loads(Path("reports/p01_purdue_publication_probe_20261212.json").read_text())
    s=prior["supplements"][0]
    blob,url,ctype=fetch(s["url"],s["bytes"])
    if len(blob)!=s["bytes"] or digest(blob)!=s["sha256"]:
        raise ValueError("supplement pin mismatch")
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        if len(z.infolist())>1000 or sum(x.file_size for x in z.infolist())>64*1024**2 or z.testzip() is not None:
            raise ValueError("DOCX integrity/expansion")
        x=z.read("word/document.xml")
        if len(x)>8*1024**2 or b"<!DOCTYPE" in x.upper() or b"<!ENTITY" in x.upper():
            raise ValueError("XML guard")
        root=ET.fromstring(x)
        ns="{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        paras=[" ".join("".join(t.text or "" for t in p.iter(ns+"t")).split()) for p in root.iter(ns+"p")]
    if len(paras)!=2352:raise ValueError("paragraph count")
    # Review only bounded metadata context, not per-vehicle tables or predictions.
    indices=[10,11,12,14,2337,2338,2339,2340,2341,2342]
    context=[{"paragraph":i,"context":paras[i][:450]} for i in indices]
    # Log short context for manual scholarly source mapping; not a full document copy.
    print(json.dumps({"doi":DOI,"supplement_sha256":digest(blob),"paragraph_count":len(paras),
        "context_review":context,"raw_telemetry_acquired":False,
        "independent_cohort_admitted":False,"physical_identity_verified":False,
        "scientific_acceptance":False},sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":
    main()
