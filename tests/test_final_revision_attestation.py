import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import pytest

P=Path(__file__).resolve().parents[1]/"scripts/run_final_revision_attested.py"
s=importlib.util.spec_from_file_location("attested",P);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)

def fixture(tmp,monkeypatch):
    root=tmp/"repo";root.mkdir();(root/"components").mkdir()
    packages=tmp/"packages";packages.mkdir()
    pins={}
    for k in ("battery","motor","inverter","thermal","charging"):
        p=packages/(k+".zip");p.write_bytes(k.encode())
        pins[k]=dict(file=p.name,sha256=m.sha(p))
    (root/"components/research_packages.json").write_text(json.dumps({"packages":pins}))
    for args in (["init"],["add","."],["-c","user.name=Test","-c","user.email=test@example.invalid","commit","-m","fixture"]):
        subprocess.run(["git","-C",str(root),*args],check=True,capture_output=True)
    monkeypatch.setattr(m,"ROOT",root)
    return root,packages

def fake_output(out):
    z=dict(schema_version="healthcar.final_research_run.v1",status="passed",do_not_consume=False,source_streams=18,journals=22,
           full_g5_acceptance=False,full_g6_acceptance=False,independent_ev_validation=False)
    for key,rel in (("workflow_sha256","workflow/workflows.json"),("bridge_sha256","source_bridge/summary.json"),("journal_sha256","journals/summary.json")):
        p=out/rel;p.parent.mkdir(parents=True);p.write_text("{}");z[key]=m.sha(p)
    (out/"summary.json").write_text(json.dumps(z))

def test_clean_and_dirty_revision(tmp_path,monkeypatch):
    root,packages=fixture(tmp_path,monkeypatch)
    assert len(m.revision(root)["commit"])==40
    (root/"dirty").write_text("not tracked")
    with pytest.raises(ValueError,match="clean"):m.revision(root)

def test_archive_hash_mismatch(tmp_path,monkeypatch):
    root,packages=fixture(tmp_path,monkeypatch)
    assert len(m.archives(root,packages))==5
    (packages/"motor.zip").write_text("wrong")
    with pytest.raises(ValueError,match="hash mismatch"):m.archives(root,packages)

def test_receipt_digest_mismatch(tmp_path):
    out=tmp_path/"out";fake_output(out)
    assert m.inspect_receipt(out)["journals"]==22
    (out/"journals/summary.json").write_text("bad")
    with pytest.raises(ValueError,match="child receipt hash"):m.inspect_receipt(out)

@pytest.mark.parametrize("mutate",["none","revision","archive","failed_child"])
def test_full_wrapper_fixture(tmp_path,monkeypatch,mutate):
    root,packages=fixture(tmp_path,monkeypatch);out=tmp_path/"out"
    real=m.subprocess.run
    def child(cmd,**kw):
        if len(cmd)>1 and str(cmd[1]).endswith("run_healthcar_final.py"):
            fake_output(out)
            if mutate=="revision":(root/"dirty").write_text("changed")
            if mutate=="archive":(packages/"motor.zip").write_text("changed")
            if mutate=="failed_child":raise subprocess.CalledProcessError(1,cmd)
            return subprocess.CompletedProcess(cmd,0)
        return real(cmd,**kw)
    monkeypatch.setattr(m.subprocess,"run",child)
    if mutate=="none":
        z=m.run(packages,out,4)
        assert z["commit"]==m.revision(root)["commit"]
        assert z["archives"]==m.archives(root,packages)
        assert json.loads((out/"revision_attestation.json").read_text())==z
    else:
        with pytest.raises((ValueError,subprocess.CalledProcessError)):m.run(packages,out,4)
        assert not (out/"revision_attestation.json").exists()
