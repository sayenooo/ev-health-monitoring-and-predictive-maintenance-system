"""Read only the pinned public Li V3 README's diagnostic-code declarations."""
import hashlib,json,re,tempfile,urllib.request
from pathlib import Path
import libarchive
from audit_li_v3_snapshot_overlap import SHA,MD5,SIZE

README="Data & Code/readme.txt"
README_SHA="4e78818f5c89bbd564e48a7001621fbcc0c95012d98a79da2ae8b669e4611313"
def main():
    with urllib.request.urlopen("https://zenodo.org/api/records/23980122",timeout=60) as f:meta=json.load(f)
    es=[e for e in meta["files"] if e["key"]=="Data & Code.rar"]
    assert len(es)==1
    e=es[0];assert int(e["size"])==SIZE and e["checksum"]=="md5:"+MD5
    with tempfile.TemporaryDirectory(prefix="li-v3-readme-") as tmp:
        p=Path(tmp)/"source.rar"
        m=hashlib.md5();s=hashlib.sha256();n=0
        with urllib.request.urlopen(e["links"]["self"],timeout=120) as f,p.open("xb") as out:
            while block:=f.read(1024*1024):
                n+=len(block);assert n<=SIZE;m.update(block);s.update(block);out.write(block)
        assert n==SIZE and m.hexdigest()==MD5 and s.hexdigest()==SHA
        raw=None
        with libarchive.file_reader(str(p)) as archive:
            for member in archive:
                if member.pathname!=README:continue
                assert raw is None and member.isreg and member.size==1004
                raw=b"".join(member.get_blocks())
        assert raw is not None and len(raw)==1004 and hashlib.sha256(raw).hexdigest()==README_SHA
        lines=raw.decode("utf-8-sig",errors="strict").splitlines()
        assert len(lines)==14
        # Public explanatory line, not vehicle or raw telemetry.
        line=lines[5]
        assert len(line)<=800 and all(re.search(r"\b"+c+r"\b",line) for c in ("EI","ASD","ACD","ISC"))
        print(json.dumps({"source_sha256":SHA,"readme_sha256":README_SHA,"line_number":6,
          "public_label_declaration":line,"numeric_mapping_requires_review":True,
          "physical_identity_verified":False,"field_cohort_admitted":False,
          "publisher_code_executed":False,"raw_data_published":False},sort_keys=True),flush=True)
if __name__=="__main__":main()
