"""Descriptive voltage feature census on previously exposed Li V3 snapshots."""
import csv,hashlib,io,json,tempfile,urllib.request
from pathlib import Path,PurePosixPath
import numpy as np
import libarchive
from audit_li_v3_snapshot_overlap import SHA,MD5,SIZE,N

FEATURES=("mean_abs_peer_residual_mv","p95_abs_peer_residual_mv",
          "signed_mean_peer_residual_mv","residual_sd_mv",
          "max_abs_residual_step_mv","abs_residual_change_mv",
          "voltage_range_mv","fraction_unique_peer_extreme")

def features(a):
    assert a.shape==(50,14) and np.isfinite(a).all()
    out=[]
    for j in range(14):
        peers=np.delete(a,j,axis=1)
        v=a[:,j];r=v-np.median(peers,axis=1)
        out.append([np.mean(np.abs(r)),np.quantile(np.abs(r),.95),np.mean(r),
                    np.std(r),np.max(np.abs(np.diff(r))),abs(r[-1]-r[0]),
                    np.ptp(v),np.mean((v>peers.max(axis=1))|(v<peers.min(axis=1)))])
    return np.asarray(out)

def concordance(a,b):
    d=a[:,None]-b[None,:]
    return float(np.mean((d>0)+.5*(d==0)))

def selftest():
    a=np.full((50,14),3800.);a[:,0]+=20
    f=features(a)
    assert f[0,0]==20 and f[0,-1]==1 and np.all(f[1:,0]==0)
    assert np.array_equal(features(a+100),f)
    assert np.array_equal(features(a[:,::-1]),f[::-1])
    assert concordance(np.array([1,2]),np.array([1,2]))==.5

def main():
    selftest()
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
        data={};labels={}
        with libarchive.file_reader(str(p)) as archive:
            for member in archive:
                path=PurePosixPath(member.pathname)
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
        summaries={}
        for code in range(5):
            mask=y==code; vals=x[mask]
            summaries[str(code)]={"cells":int(mask.sum()),"snapshots":int(mask.any(axis=1).sum()),
                "features":{name:{"q25":float(np.quantile(vals[:,i],.25)),"median":float(np.median(vals[:,i])),"q75":float(np.quantile(vals[:,i],.75))}
                            for i,name in enumerate(FEATURES)}}
        comparisons={}
        # Equal weight to each mixed-label snapshot. No pooling independent cell claims.
        for code in ("any_nonzero","1","2","3","4"):
            records=[]
            for a,lab in zip(x,y):
                pos=lab!=0 if code=="any_nonzero" else lab==int(code)
                neg=lab==0
                if not pos.any() or not neg.any():continue
                records.append([concordance(a[pos,i],a[neg,i]) for i in range(len(FEATURES))])
            c=np.asarray(records)
            comparisons[code]={"mixed_snapshots":len(records),"features":{
                name:{"mean_within_snapshot_concordance":float(c[:,i].mean()),
                      "median_within_snapshot_concordance":float(np.median(c[:,i]))}
                for i,name in enumerate(FEATURES)}}
    print(json.dumps({"source_sha256":SHA,"snapshot_count":N,"cell_snapshot_count":int(y.size),
         "feature_names":FEATURES,"label_summaries":summaries,"within_snapshot_comparisons":comparisons,
         "synthetic_guards_passed":True,"scope":"descriptive within previously exposed snapshots; not independent evaluation",
         "label_semantics_adjudicated":False,"physical_vehicle_identity_verified":False,
         "fault_onset_verified":False,"model_trained":False,"model_promoted":False,
         "field_cohort_admitted":False,"raw_data_published":False},sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":main()
