import hashlib
import importlib.util
import json
from pathlib import Path
import pytest

spec=importlib.util.spec_from_file_location('combined_pinned',Path(__file__).resolve().parents[1]/'scripts/verify_combined_pinned_runtime.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

@pytest.mark.parametrize('mode,message',[('missing','No such file'),('corrupt','archive hash mismatch'),('reference','source reference inventory mismatch'),('existing','fresh output')])
def test_preflight_rejects_without_success_receipt(tmp_path,monkeypatch,mode,message):
    root=tmp_path/'repo';(root/'components').mkdir(parents=True)
    packs=tmp_path/'packages';packs.mkdir();registry={}
    for key in ('battery','motor','inverter','thermal','charging'):
        data=key.encode();name=key+'.zip';registry[key]=dict(file=name,sha256=hashlib.sha256(data).hexdigest())
        if key=='battery' and mode=='missing':continue
        (packs/name).write_bytes(b'bad' if key=='battery' and mode=='corrupt' else data)
    (root/'components/research_packages.json').write_text(json.dumps({'packages':registry}))
    ref=tmp_path/'ref.json';ref.write_text(json.dumps({'streams':{}}));out=tmp_path/'out'
    if mode=='existing':out.mkdir()
    monkeypatch.setattr(m,'ROOT',root)
    with pytest.raises((ValueError,FileNotFoundError),match=message):m.verify(packs,out,ref,1)
    assert not (out/'workflows.json').exists()
