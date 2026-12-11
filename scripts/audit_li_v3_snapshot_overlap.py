"""Pinned Li V3 voltage snapshot overlap census; no independent vehicle claims."""
import csv,hashlib,io,json,tempfile,urllib.request
from pathlib import Path,PurePosixPath
from collections import Counter,defaultdict
import numpy as np
import libarchive

SHA="10608cb216a5b560d233b76d918217f63ae28c85c491c01a3ba37a80388026e3"
MD5="33d92788aa81eb78b5184a106140ad02"
SIZE=20779637
N=3407

def digest(a):
    # Canonical numeric little-endian float64, not text formatting.
    return hashlib.sha256(np.asarray(a,dtype="<f8").tobytes(order="C")).digest()

def census(data,labels,length):
    groups={}
    for sid,a in data.items():
        # Count distinct snapshot membership, not repeated windows within a snapshot.
        for h in {digest(a[j:j+length]) for j in range(51-length)}:
            s=groups.get(h)
            if s is None:groups[h]=sid
            elif isinstance(s,set):s.add(sid)
            elif s!=sid:groups[h]={s,sid}
    shared=[v for v in groups.values() if isinstance(v,set)]
    parent={sid:sid for sid in data}
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    for g in shared:
        first=next(iter(g))
        for sid in g:parent[find(sid)]=find(first)
    components=Counter(find(sid) for sid in data)
    return {"window_rows":length,"unique_window_digests":len(groups),
        "cross_snapshot_shared_digests":len(shared),
        "snapshots_in_shared_groups":len({s for g in shared for s in g}),
        "component_count":len(components),"largest_component":max(components.values()),
        "non_singleton_components":sum(v>1 for v in components.values()),
        "shared_groups_with_different_label_vectors":sum(len({labels[s] for s in g})>1 for g in shared),
        "shared_groups_with_different_binary_snapshot_labels":sum(len({any(labels[s]) for s in g})>1 for g in shared)}

def selftest():
    a=np.arange(700,dtype=float).reshape(50,14)
    x={"a":a,"b":a.copy(),"c":a+99999}
    y={"a":(0,)*14,"b":(1,)*14,"c":(0,)*14}
    z=census(x,y,50)
    assert z["cross_snapshot_shared_digests"]==1 and z["largest_component"]==2
    assert z["shared_groups_with_different_binary_snapshot_labels"]==1

def main():
    selftest()
    with urllib.request.urlopen("https://zenodo.org/api/records/23980122",timeout=60) as f:
        meta=json.load(f)
    entries=[x for x in meta["files"] if x["key"]=="Data & Code.rar"]
    assert len(entries)==1
    entry=entries[0]
    assert int(entry["size"])==SIZE and entry["checksum"]=="md5:"+MD5
    with tempfile.TemporaryDirectory(prefix="li-v3-overlap-") as tmp:
        p=Path(tmp)/"source.rar"
        md5=hashlib.md5();sha=hashlib.sha256();size=0
        with urllib.request.urlopen(entry["links"]["self"],timeout=120) as f,p.open("xb") as out:
            while block:=f.read(1024*1024):
                size+=len(block)
                if size>SIZE:raise ValueError("source size")
                md5.update(block);sha.update(block);out.write(block)
        assert size==SIZE and md5.hexdigest()==MD5 and sha.hexdigest()==SHA
        data={};labels={}
        with libarchive.file_reader(str(p)) as archive:
            for member in archive:
                path=PurePosixPath(member.pathname)
                parts=[s.lower() for s in path.parts[:-1]]
                if path.suffix.lower()!=".csv" or not ("data" in parts or "label" in parts):continue
                assert not path.is_absolute() and ".." not in path.parts and member.isreg and 0<member.size<1024*1024
                raw=b"".join(member.get_blocks())
                assert len(raw)==member.size
                rows=list(csv.reader(io.StringIO(raw.decode("utf-8-sig"))))
                sid=path.stem
                if "data" in parts:
                    assert sid not in data and rows[0]==[f"V {i}" for i in range(1,15)] and len(rows)==51
                    a=np.asarray(rows[1:],dtype=float)
                    assert a.shape==(50,14) and np.isfinite(a).all()
                    data[sid]=a
                else:
                    assert sid not in labels and rows[0]==["0"] and len(rows)==15 and all(len(r)==1 for r in rows[1:])
                    vals=tuple(float(r[0]) for r in rows[1:])
                    assert all(v in (0,1,2,3,4) for v in vals)
                    labels[sid]=tuple(int(v) for v in vals)
        assert len(data)==len(labels)==N and set(data)==set(labels)
        assert sum(any(v) for v in labels.values())==2236
        results=[census(data,labels,n) for n in (50,25,10)]
    print(json.dumps({"source_sha256":SHA,"source_md5":MD5,"snapshot_count":N,
        "selected_csv_members":2*N,"numeric_values":N*700,"censuses":results,
        "scope":"exact ordered multichannel fragment equality; not vehicle identification",
        "physical_vehicle_identity_verified":False,"fault_onset_verified":False,
        "field_cohort_admitted":False,"model_trained":False,"raw_data_published":False,
        "synthetic_guards_passed":True},sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":main()
