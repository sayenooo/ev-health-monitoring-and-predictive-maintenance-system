"""Publisher-pinned Li V3 read-only README and Python AST audit; never execute source."""
import ast,csv,hashlib,io,json,re,tempfile,urllib.request
from pathlib import Path,PurePosixPath
import libarchive
from audit_li_v3_snapshot_overlap import SHA,MD5,SIZE

TERMS=re.compile(r"\b(?:label\w*|class_names|classes|class_map|fault\w*|vehicle\w*|group\w*|split\w*|fold\w*|confiden\w*|ground.truth|FF|EI|ASD|ACD|ISC)\b",re.I)
CODE=re.compile(r"\b(?:FF|EI|ASD|ACD|ISC|fault.free|excessive inconsistency|abnormal self.discharge|abnormal capacity degradation|internal short circuit)\b",re.I)

def static_python(text):
    tree=ast.parse(text)
    maps=[]
    # Only class-name dictionaries, ordered lists/tuples, no code execution.
    for node in ast.walk(tree):
        if not isinstance(node,(ast.Dict,ast.List,ast.Tuple)):continue
        try:v=ast.literal_eval(node)
        except (ValueError,TypeError,SyntaxError):continue
        if isinstance(v,dict) and 2<=len(v)<=8 and all(isinstance(k,(str,int)) and isinstance(x,(str,int)) for k,x in v.items()):
            if any(isinstance(x,str) and CODE.search(x) for x in list(v)+list(v.values())):
                maps.append({"line":node.lineno,"literal":{str(k):x for k,x in v.items()}})
        elif isinstance(v,(list,tuple)) and 2<=len(v)<=8 and all(isinstance(x,str) for x in v) and all(CODE.search(x) for x in v):
            maps.append({"line":node.lineno,"ordered_names":list(v)})
    calls=[]
    for node in ast.walk(tree):
        if isinstance(node,ast.Call):
            name=node.func.id if isinstance(node.func,ast.Name) else node.func.attr if isinstance(node.func,ast.Attribute) else ""
            if re.search(r"split|fold|group|read_csv|loadtxt",name,re.I):
                calls.append({"line":node.lineno,"call":name,"keyword_names":[k.arg for k in node.keywords if k.arg]})
    return {"class_name_literals":maps,"relevant_calls":calls,
            "keyword_line_numbers":[i for i,line in enumerate(text.splitlines(),1) if TERMS.search(line)]}

def main():
    with urllib.request.urlopen("https://zenodo.org/api/records/23980122",timeout=60) as f:meta=json.load(f)
    entries=[x for x in meta["files"] if x["key"]=="Data & Code.rar"]
    assert len(entries)==1
    e=entries[0];assert int(e["size"])==SIZE and e["checksum"]=="md5:"+MD5
    with tempfile.TemporaryDirectory(prefix="li-v3-provenance-") as tmp:
        p=Path(tmp)/"source.rar"
        m=hashlib.md5();s=hashlib.sha256();n=0
        with urllib.request.urlopen(e["links"]["self"],timeout=120) as f,p.open("xb") as out:
            while block:=f.read(1024*1024):
                n+=len(block);assert n<=SIZE;m.update(block);s.update(block);out.write(block)
        assert n==SIZE and m.hexdigest()==MD5 and s.hexdigest()==SHA
        docs=[];code=[];other_csv=[];data_count=label_count=0
        with libarchive.file_reader(str(p)) as archive:
            for member in archive:
                path=PurePosixPath(member.pathname)
                parts=[x.lower() for x in path.parts[:-1]]
                ext=path.suffix.lower()
                if ext==".csv" and ("data" in parts or "label" in parts):
                    data_count+=int("data" in parts);label_count+=int("label" in parts);continue
                if ext not in (".csv",".py",".txt"):continue
                assert not path.is_absolute() and ".." not in path.parts and member.isreg and 0<member.size<8*1024**2
                raw=b"".join(member.get_blocks());assert len(raw)==member.size
                text=raw.decode("utf-8-sig",errors="strict")
                row={"member":str(path),"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
                if ext==".py":
                    row.update(static_python(text));code.append(row)
                elif ext==".txt":
                    # Public explanatory README only; retain bounded lines explicitly
                    # naming fault classes, not telemetry, identifiers or raw data.
                    row["line_count"]=len(text.splitlines())
                    row["class_mentions"]=[{"line":i,"terms":sorted(set(m.group(0) for m in CODE.finditer(line)))} for i,line in enumerate(text.splitlines(),1) if CODE.search(line)]
                    row["label_group_keyword_lines"]=[i for i,line in enumerate(text.splitlines(),1) if TERMS.search(line)]
                    docs.append(row)
                else:
                    # Header schema tokens only, never log arbitrary headers/IDs.
                    header=next(csv.reader(io.StringIO(text)),[])
                    row["header_width"]=len(header)
                    row["identity_or_split_header_columns"]=[{"index":i,"tokens":sorted(set(m.group(0).lower() for m in TERMS.finditer(v)))} for i,v in enumerate(header) if TERMS.search(v)]
                    other_csv.append(row)
        assert data_count==label_count==3407
    print(json.dumps({"source_sha256":SHA,"readme":docs,"python_static":code,"other_csv_schema":other_csv,
        "data_count":data_count,"label_count":label_count,"publisher_code_executed":False,
        "raw_csv_rows_published":False,"physical_vehicle_identity_verified":False,"fault_onset_verified":False,
        "field_cohort_admitted":False},sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":main()
