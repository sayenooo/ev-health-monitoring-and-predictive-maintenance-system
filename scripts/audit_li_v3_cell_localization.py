"""Secondary no-fit localization audit on previously exposed Li V3 snapshots."""
import csv,hashlib,io,json,tempfile,urllib.request,math,re
from pathlib import Path,PurePosixPath
import numpy as np
import libarchive
from audit_li_v3_snapshot_overlap import SHA,MD5,SIZE,N
from audit_li_v3_cell_features import FEATURES,features,selftest as feature_selftest

def topk(score,positive,k):
    # Uniform tie-breaking expectation; no dependence on channel order.
    threshold=np.sort(score)[-k]
    above=score>threshold; tied=score==threshold
    slots=k-int(above.sum()); size=int(tied.sum())
    hit=int((above&positive).sum()); tied_pos=int((tied&positive).sum())
    expected=hit+slots*tied_pos/size
    miss=0. if hit else (math.comb(size-tied_pos,slots)/math.comb(size,slots) if size-tied_pos>=slots else 0.)
    return expected,1-miss

def selftest():
    s=np.array([3.,2.,2.,1.]);p=np.array([False,True,False,False])
    assert topk(s,p,1)==(0.,0.)
    assert topk(s,p,2)==(.5,.5)
    assert topk(s,p,3)==(1.,1.)
    assert topk(s[::-1],p[::-1],2)==(.5,.5)

def load():
    feature_selftest()
    with urllib.request.urlopen("https://zenodo.org/api/records/23980122",timeout=60) as f:meta=json.load(f)
    es=[x for x in meta["files"] if x["key"]=="Data & Code.rar"]
    assert len(es)==1
    e=es[0];assert int(e["size"])==SIZE and e["checksum"]=="md5:"+MD5
    with tempfile.TemporaryDirectory(prefix="li-v3-features-") as tmp:
        p=Path(tmp)/"source.rar"
        m=hashlib.md5();s=hashlib.sha256();n=0
        with urllib.request.urlopen(e["links"]["self"],timeout=120) as f,p.open("xb") as out:
            while block:=f.read(1024*1024):
                n+=len(block);assert n<=SIZE;m.update(block);s.update(block);out.write(block)
        assert n==SIZE and m.hexdigest()==MD5 and s.hexdigest()==SHA
        data={};labels={};readme=None
        with libarchive.file_reader(str(p)) as archive:
            for member in archive:
                path=PurePosixPath(member.pathname)
                if member.pathname=="Data & Code/readme.txt":
                    assert readme is None and member.isreg and member.size==1004
                    raw=b"".join(member.get_blocks())
                    assert hashlib.sha256(raw).hexdigest()=="4e78818f5c89bbd564e48a7001621fbcc0c95012d98a79da2ae8b669e4611313"
                    readme=raw.decode("utf-8-sig").splitlines()
                    continue
                parts=[x.lower() for x in path.parts[:-1]]
                if path.suffix.lower()!=".csv" or not ("data" in parts or "label" in parts):continue
                assert not path.is_absolute() and ".." not in path.parts and member.isreg and 0<member.size<1024*1024
                raw=b"".join(member.get_blocks());assert len(raw)==member.size
                rows=list(csv.reader(io.StringIO(raw.decode("utf-8-sig"))))
                sid=path.stem
                if "data" in parts:
                    assert sid not in data and rows[0]==[f"V {i}" for i in range(1,15)] and len(rows)==51
                    a=np.asarray(rows[1:],dtype=float)
                    data[sid]=features(a)
                else:
                    assert sid not in labels and rows[0]==["0"] and len(rows)==15 and all(len(x)==1 for x in rows[1:])
                    a=np.asarray([float(x[0]) for x in rows[1:]])
                    assert np.isin(a,[0,1,2,3,4]).all()
                    labels[sid]=a.astype(int)
        assert len(data)==len(labels)==N and set(data)==set(labels)
        keys=sorted(data)
        x=np.stack([data[k] for k in keys]);y=np.stack([labels[k] for k in keys])
        assert x.shape==(N,14,len(FEATURES)) and y.shape==(N,14) and np.isfinite(x).all()
        assert np.bincount(y.ravel(),minlength=5).tolist()==[44802,1659,426,503,308]
        assert readme is not None and len(readme)==14
        # Log only bounded public declarations potentially relevant to numeric mapping.
        relevant=[]
        for i,line in enumerate(readme,1):
            if len(line)<=800 and re.search(r"label|class|(?:^|\\W)[0-4]\\s*[:=]",line,re.I):
                relevant.append({"line":i,"public_declaration":line})
        return x,y,relevant

def main():
    selftest()
    x,y,readme=load()
    result={}
    for code in ("any_nonzero","1","2","3","4"):
        mask=y!=0 if code=="any_nonzero" else y==int(code)
        selected=mask.any(axis=1)
        positives=mask[selected]
        data=x[selected]
        n=len(data)
        assert n>0
        rows={}
        for i,name in enumerate(FEATURES):
            # Larger-is-more-anomalous; signed residual stays signed per original protocol.
            score=data[:,:,i]
            rows[name]={}
            for k in (1,2,3):
                pairs=np.asarray([topk(a,p,k) for a,p in zip(score,positives)])
                hits=pairs[:,0]
                rows[name][str(k)]={"expected_hit_at_k":float(pairs[:,1].mean()),
                    "mean_precision_at_k":float(np.mean(hits/k)),
                    "mean_recall_at_k":float(np.mean(hits/positives.sum(axis=1)))}
        random={}
        for k in (1,2,3):
            pairs=np.asarray([topk(np.zeros(14),p,k) for p in positives])
            random[str(k)]={"expected_hit_at_k":float(pairs[:,1].mean()),
                "mean_precision_at_k":float(np.mean(pairs[:,0]/k)),
                "mean_recall_at_k":float(np.mean(pairs[:,0]/positives.sum(axis=1)))}
        result[code]={"positive_snapshots":n,"positive_cell_records":int(positives.sum()),
            "features":rows,"uniform_random_ranking":random}
    print(json.dumps({"source_sha256":SHA,"snapshot_count":N,
        "all_zero_snapshots":int((y==0).all(axis=1).sum()),
        "public_readme_declarations":readme,"results":result,
        "scope":"conditional descriptive cell ranking on previously exposed positive snapshots",
        "synthetic_guards_passed":True,"numeric_code_mapping_requires_review":True,
        "model_trained":False,"physical_vehicle_identity_verified":False,
        "fault_onset_verified":False,"field_cohort_admitted":False,"model_promoted":False,
        "raw_data_published":False},sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":main()
