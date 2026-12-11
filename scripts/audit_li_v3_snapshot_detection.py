"""Exploratory Li V3 snapshot threshold transfer, NOT vehicle-independent validation."""
import json
import numpy as np
from sklearn.metrics import roc_auc_score,average_precision_score
from audit_li_v3_cell_localization import load,FEATURES,SHA,N

def threshold(normal):
    # Strict greater-than alert, at most floor(n/10) calibration false positives.
    normal=np.sort(np.asarray(normal,dtype=float))
    if not len(normal) or not np.isfinite(normal).all():raise ValueError("invalid calibration")
    return float(normal[len(normal)-1-len(normal)//10])

def counts(y,p):
    tp=int((y&p).sum());fp=int((~y&p).sum());tn=int((~y&~p).sum());fn=int((y&~p).sum())
    return {"tp":tp,"fp":fp,"tn":tn,"fn":fn,
        "recall":tp/(tp+fn) if tp+fn else None,
        "fpr":fp/(fp+tn) if fp+tn else None,
        "precision":tp/(tp+fp) if tp+fp else None}

def check():
    a=np.arange(10,dtype=float)
    assert threshold(a)==8 and int((a>threshold(a)).sum())==1
    assert threshold(np.ones(20))==1 and not (np.ones(20)>threshold(np.ones(20))).any()
    assert threshold(np.arange(9))==8
    assert counts(np.array([True,False]),np.array([True,False]))["recall"]==1
    assert counts(np.array([True]),np.array([False]))["fpr"] is None

def main():
    check()
    x,labels,_=load()
    y=(labels!=0).any(axis=1)
    assert len(y)==N and y.sum()==2236 and (~y).sum()==1171
    # Existing loader sorts paired filename stems lexicographically. This is
    # an arbitrary release ordering, not chronological or vehicle grouping.
    # Keep neighboring positions together; no random snapshot shuffle.
    blocks=np.array_split(np.arange(N),5)
    scores=x.max(axis=1)
    folds=[]
    for i,test in enumerate(blocks):
        cal=np.concatenate([b for j,b in enumerate(blocks) if j!=i])
        assert not np.intersect1d(cal,test).size
        normal=cal[~y[cal]]
        assert len(normal)>0
        result={}
        for j,name in enumerate(FEATURES):
            z=scores[:,j]
            t=threshold(z[normal])
            cal_fp=int((z[normal]>t).sum())
            assert cal_fp<=len(normal)//10
            yt=y[test];zt=z[test]
            c=counts(yt,zt>t)
            c.update(threshold=t,calibration_normal_count=len(normal),calibration_false_positives=cal_fp,
                calibration_fpr=cal_fp/len(normal),
                roc_auc=float(roc_auc_score(yt,zt)) if np.unique(yt).size==2 else None,
                average_precision=float(average_precision_score(yt,zt)) if np.unique(yt).size==2 else None)
            result[name]=c
        folds.append({"block":i+1,"calibration_count":len(cal),"test_count":len(test),
            "test_positive":int(y[test].sum()),"test_negative":int((~y[test]).sum()),"features":result})
    summary={}
    for name in FEATURES:
        rows=[f["features"][name] for f in folds]
        a={k:sum(row[k] for row in rows) for k in ("tp","fp","tn","fn")}
        assert a["tp"]+a["fn"]==2236 and a["fp"]+a["tn"]==1171
        a.update(recall=a["tp"]/2236,fpr=a["fp"]/1171,
            precision=a["tp"]/(a["tp"]+a["fp"]) if a["tp"]+a["fp"] else None,
            mean_within_block_auc=float(np.mean([r["roc_auc"] for r in rows if r["roc_auc"] is not None])) if any(r["roc_auc"] is not None for r in rows) else None,
            auc_evaluable_blocks=sum(r["roc_auc"] is not None for r in rows),
            mean_within_block_ap=float(np.mean([r["average_precision"] for r in rows if r["average_precision"] is not None])) if any(r["average_precision"] is not None for r in rows) else None,
            both_recall_fpr_numeric_targets_blocks=sum(r["recall"] is not None and r["fpr"] is not None and r["recall"]>=.7 and r["fpr"]<=.1 for r in rows))
        summary[name]=a
    print(json.dumps({"source_sha256":SHA,"snapshot_count":N,"positive_snapshots":2236,"negative_snapshots":1171,
        "folds":folds,"summary":summary,"scope":"secondary retrospective release-order block threshold transfer",
        "synthetic_guards_passed":True,"calibration_test_snapshot_overlap":False,
        "physical_vehicle_identity_verified":False,"pre_event_clock_verified":False,
        "independent_vehicle_validation":False,"field_cohort_admitted":False,
        "model_trained":False,"model_promoted":False,"raw_data_published":False},
        sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":main()
