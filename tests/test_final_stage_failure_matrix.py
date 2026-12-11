"""Controlled fixtures, not execution of original source archives.
Real final.run orchestration and receipt publication are exercised.
"""
import hashlib
import json
import sys
from pathlib import Path
import pytest

SCRIPTS=Path(__file__).resolve().parents[1]/"scripts"
sys.path.insert(0,str(SCRIPTS))
try:
    import run_healthcar_final as final
finally:
    sys.path.remove(str(SCRIPTS))

STAGES=("verify","bridge","journals")
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def install(monkeypatch, fail=None):
    calls=[]
    def stage(name,out,filename):
        calls.append(name)
        out.mkdir()
        (out/filename).write_text(json.dumps({"fixture":name},sort_keys=True))
        if fail==name:
            raise OSError("injected "+name+" failure after child output")
    def verify(p,w,r,workers):
        stage("verify",w,"workflows.json")
    def bridge(w,b,r):
        stage("bridge",b,"summary.json")
    def journals(b,j,r):
        stage("journals",j,"summary.json")
        return dict(status="failed" if fail=="journal_validation" else "passed",
                    totals=final.unified.PINNED,journals=22)
    monkeypatch.setattr(final,"verify",verify)
    monkeypatch.setattr(final,"bridge",bridge)
    monkeypatch.setattr(final.unified,"audit",journals)
    if fail=="receipt_digest":
        real_digest=final.digest
        def broken(p):
            if p.parent.name=="journals":raise OSError("injected receipt digest failure")
            return real_digest(p)
        monkeypatch.setattr(final,"digest",broken)
    elif fail=="receipt_write":
        real=Path.write_text
        def broken(p,*a,**kw):
            if p.name=="summary.json.partial":
                p.write_bytes(b'{"partial":')
                raise OSError("injected final receipt write failure")
            return real(p,*a,**kw)
        monkeypatch.setattr(Path,"write_text",broken)
    elif fail=="receipt_rename":
        real=Path.replace
        def broken(p,*a,**kw):
            if p.name=="summary.json.partial":raise OSError("injected final receipt rename failure")
            return real(p,*a,**kw)
        monkeypatch.setattr(Path,"replace",broken)
    return calls

def inventory(root):
    return {p.relative_to(root).as_posix():digest(p) for p in root.rglob("*") if p.is_file()}

@pytest.mark.parametrize("failure",[*STAGES,"journal_validation","receipt_digest","receipt_write","receipt_rename"])
def test_fail_closed_and_fresh_recovery(tmp_path,monkeypatch,failure):
    packages=tmp_path/"packages";packages.mkdir()
    (packages/"fixture.txt").write_text("controlled archive placeholder, no source measurements")
    before=inventory(packages)
    failed=tmp_path/"failed"
    with monkeypatch.context() as m:
        calls=install(m,failure)
        with pytest.raises((OSError,ValueError)):
            final.run(packages,failed)
        expected=STAGES[:STAGES.index(failure)+1] if failure in STAGES else STAGES
        assert tuple(calls)==expected
        assert not (failed/"summary.json").exists()
        if failure in ("receipt_write","receipt_rename"):
            assert (failed/"summary.json.partial").is_file()
        bad_inventory=inventory(failed)
        with pytest.raises(ValueError,match="fresh"):
            final.run(packages,failed)
        assert inventory(failed)==bad_inventory
        assert inventory(packages)==before
    with monkeypatch.context() as m:
        calls=install(m)
        first=tmp_path/"fresh1";second=tmp_path/"fresh2"
        a=final.run(packages,first)
        b=final.run(packages,second)
        assert tuple(calls)==STAGES+STAGES
        assert a==b
        assert (first/"summary.json").read_bytes()==(second/"summary.json").read_bytes()
        for d in (first,second):
            assert not (d/"summary.json.partial").exists()
            assert a["workflow_sha256"]==digest(d/"workflow/workflows.json")
            assert a["bridge_sha256"]==digest(d/"source_bridge/summary.json")
            assert a["journal_sha256"]==digest(d/"journals/summary.json")
        assert not a["full_g5_acceptance"] and not a["full_g6_acceptance"]
        assert not a["independent_ev_validation"]
        assert inventory(packages)==before

@pytest.mark.parametrize("workers",[0,5,True,1.5])
def test_invalid_worker_count_precedes_creation(tmp_path,workers):
    p=tmp_path/"packages";p.mkdir();out=tmp_path/"run"
    with pytest.raises(ValueError,match="workers"):final.run(p,out,workers)
    assert not out.exists()
