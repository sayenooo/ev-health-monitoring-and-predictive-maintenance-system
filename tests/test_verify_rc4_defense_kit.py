import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import verify_rc4_defense_kit as v
def kit(tmp_path,monkeypatch,case=None):
    contents={"RC4/demo.txt":b"frozen","later-notes/note.txt":b"note"}
    monkeypatch.setattr(v,"PINS",{"demo.txt":v.blob(b"frozen")})
    monkeypatch.setattr(v,"NOTES",{"note.txt"})
    if case=="repin":contents["RC4/demo.txt"]=b"changed"
    rev="1"*40
    entries=[dict(path=p,source_revision=v.RC4 if p.startswith("RC4/") else rev,bytes=len(b),git_blob_sha1=v.blob(b),sha256=hashlib.sha256(b).hexdigest()) for p,b in contents.items()]
    if case=="digest":entries[0]["sha256"]="0"*64
    m=dict(schema="healthcar.defense-kit.v1",pinned_revision=v.RC4,notes_revision=rev,files=entries,independent_field_validation=False)
    if case=="scope":m["independent_field_validation"]=True
    p=tmp_path/"kit.zip"
    with ZipFile(p,"w") as z:
        for name,b in contents.items():z.writestr(name,b)
        z.writestr("MANIFEST.json",json.dumps(m))
        z.writestr("START-HERE.txt","instructions")
        if case=="extra":z.writestr("../extra",b"bad")
    return p
def test_extract(tmp_path,monkeypatch):
    p=kit(tmp_path,monkeypatch)
    payload,receipt=v.verify(p,hashlib.sha256(p.read_bytes()).hexdigest())
    out=tmp_path/"extracted"
    v.extract_verified(payload,out)
    assert (out/"RC4/demo.txt").read_bytes()==b"frozen"
    assert receipt["frozen_files"]==1 and not receipt["notes_authenticated"]
    with pytest.raises(FileExistsError):v.extract_verified(payload,out)
    with pytest.raises(ValueError,match="archive digest"):v.verify(p,"0"*64)
@pytest.mark.parametrize("case",["repin","digest","scope","extra"])
def test_reject_invalid(tmp_path,monkeypatch,case):
    with pytest.raises(ValueError):v.verify(kit(tmp_path,monkeypatch,case))
