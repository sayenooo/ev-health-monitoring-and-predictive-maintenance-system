"""Verify Korean commercial charging public release; no external outcome inference."""
import argparse,csv,hashlib,io,json,collections,urllib.request,zipfile
from pathlib import Path
FILES={"ChargingRecords.csv":(39952252,7605859,"09522f5d04d44a18548ac82c2b993663"),"Code.zip":(39952261,5914,"3421656f0b8a583f196d75baa1f65552")}
def require(ok,msg):
    if not ok:raise ValueError(msg)
def get(name):
    ident,size,md5=FILES[name]
    with urllib.request.urlopen(urllib.request.Request(f"https://ndownloader.figshare.com/files/{ident}",headers={"Accept-Encoding":"identity","User-Agent":"HealthCar academic audit"}),timeout=90) as r:
        b=r.read(size+1)
    require(len(b)==size and hashlib.md5(b).hexdigest()==md5,"publisher pin mismatch "+name)
    return b,dict(bytes=len(b),publisher_md5=md5,sha256=hashlib.sha256(b).hexdigest(),publisher_md5_verified=True)
def main(out):
    raw,receipt=get("ChargingRecords.csv")
    code,code_receipt=get("Code.zip")
    with zipfile.ZipFile(io.BytesIO(code)) as z:
        require(z.testzip() is None,"code CRC")
        code_receipt["members"]=[dict(name=m.filename,bytes=m.file_size) for m in z.infolist() if not m.is_dir()]
    decoded=raw.decode("utf-8-sig")
    dialect=csv.Sniffer().sniff(decoded[:8192],delimiters=",;\\t".replace("\\t","\t"))
    reader=csv.DictReader(io.StringIO(decoded),dialect=dialect)
    cols=reader.fieldnames
    print("ACTUAL_HEADER",json.dumps(cols),flush=True)
    require(cols is not None and 1<=len(cols)<=64 and len(set(cols))==len(cols),"invalid column inventory")
    norm={k.strip().lower():k for k in cols}
    require(set(cols)=={"UserID","ChargerID","ChargerCompany","Location","ChargerType","StartDay","StartTime","EndDay","EndTime","StartDatetime","EndDatetime","Duration","Demand"},"pinned header mismatch")
    sessions=set();row_keys=set();chargers=set();users=set();companies=set();missing=collections.Counter();n=0;duplicates=0;row_duplicates=0;company_chargers=set()
    for row in reader:
        require(None not in row,"unexpected extra columns")
        n+=1
        for k,v in row.items():
            if v is None or not v.strip():missing[k]+=1
        s=tuple(row[k] for k in ("ChargerCompany","ChargerID","UserID","StartDatetime","EndDatetime"));duplicates+=int(s in sessions);sessions.add(s)
        full=tuple(row[k] for k in cols);row_duplicates+=int(full in row_keys);row_keys.add(full)
        company_chargers.add((row["ChargerCompany"],row["ChargerID"]))
        chargers.add(row[norm["chargerid"]]);users.add(row[norm["userid"]])
        if "chargercompany" in norm:companies.add(row[norm["chargercompany"]])
    require(n>0,"empty data")
    result=dict(source="Figshare 22495141 v1",doi="10.6084/m9.figshare.22495141.v1",files={"ChargingRecords.csv":receipt,"Code.zip":code_receipt},
        columns=cols,published_column_count=16,actual_column_count=len(cols),column_count_matches_description=len(cols)==16,rows=n,published_row_count=72856,published_row_count_matches=n==72856,session_id_available=False,distinct_composite_session_keys=len(sessions),repeated_composite_key_instances=duplicates,exact_row_duplicate_instances=row_duplicates,distinct_charger_ids=len(chargers),distinct_company_charger_keys=len(company_chargers),
        distinct_user_codes=len(users),distinct_company_codes=len(companies),missing_cells=dict(missing),
        public_schema_has_technical_termination=False,public_schema_has_measured_prefix=False,schema_semantics_require_review=False,raw_ocpp_messages_acquired=False,
        code_executed=False,physical_identity_attested=False,model_fitted=False,independent_cohort_admitted=False,scientific_acceptance=False)
    with out.open("x") as f:json.dump(result,f,indent=2,allow_nan=False)
    print(json.dumps(result,indent=2),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);main(p.parse_args().output)
