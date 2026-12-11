"""Exploratory Autosun alert threshold transfer, not original Charging B validation."""
import hashlib
import json
import tempfile
import zipfile
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from experiment_autosun_measured_prefix_label import (
    FILES, LANDMARKS, EXPECTED_PREFIX, require, download, read_groups, prefix,
    synthetic_checks, metrics
)

def operating_point(y, p, threshold):
    y=np.asarray(y); p=np.asarray(p)
    require(len(y)==len(p) and len(y)>0 and np.isfinite(p).all(), "invalid scores")
    alert=p>=threshold
    tp=int(np.sum(alert & (y==1))); fp=int(np.sum(alert & (y==0)))
    fn=int(np.sum(~alert & (y==1))); tn=int(np.sum(~alert & (y==0)))
    require(tp+fn>0 and tn+fp>0, "both labels required")
    return dict(tp=tp,fp=fp,fn=fn,tn=tn,recall=tp/(tp+fn),fpr=fp/(fp+tn),
                alert_rate=(tp+fp)/len(y),precision=tp/(tp+fp) if tp+fp else None,
                meets_numeric_goals=(10*fp<=tn+fp and 10*tp>=7*(tp+fn)))

def choose_threshold(y,p):
    # Lowest nonnegative threshold consistent with the empirical negative budget.
    # Strictly exceed the first excluded negative score, including all ties.
    neg=np.sort(np.asarray(p)[np.asarray(y)==0])[::-1]
    require(len(neg)>0 and np.isfinite(neg).all(),"calibration negatives")
    budget=len(neg)//10
    t=float(np.nextafter(neg[budget],np.inf))
    require(np.isfinite(t),"threshold finite")
    cal=operating_point(y,p,t)
    require(cal["fp"]<=budget,"calibration FPR cap")
    return t,cal,budget

def check_threshold():
    y=np.array([0]*10+[1]*4)
    p=np.array([.9,.8,.8,.6,.5,.4,.3,.2,.1,0,.95,.85,.8,.7])
    t,cal,budget=choose_threshold(y,p)
    require(budget==1 and t>.8 and cal["fp"]==1 and cal["tp"]==2,"ties")
    t,cal,budget=choose_threshold([0,0,1,1],[.8,.2,.9,.8])
    require(budget==0 and cal["fp"]==0 and cal["tp"]==1,"zero budget")
    t,cal,budget=choose_threshold([0,0,1,1],[1.,1.,1.,.8])
    require(t>1 and cal["fp"]==0 and cal["tp"]==0,"abstain all")
    # A different test cohort cannot enter the threshold function.
    require(choose_threshold(y,p)[0]==choose_threshold(y,p)[0],"determinism")

def summarize(rows):
    total={k:sum(x[k] for x in rows) for k in ("tp","fp","fn","tn")}
    tp,fp,fn,tn=(total[k] for k in ("tp","fp","fn","tn"))
    return {**total,"recall":tp/(tp+fn),"fpr":fp/(fp+tn),
            "precision":tp/(tp+fp) if tp+fp else None,
            "alert_rate":(tp+fp)/(tp+fp+fn+tn),
            "meets_numeric_goals":10*fp<=tn+fp and 10*tp>=7*(tp+fn),
            "folds_meeting_both":sum(x["meets_numeric_goals"] for x in rows)}

def evaluate(records, owner_fold):
    owners=np.array([r[0] for r in records]); y=np.array([r[1] for r in records],dtype=int)
    group=np.array([owner_fold[o] for o in owners])
    vectors={name:np.asarray([r[pos] for r in records],dtype=float)
             for name,pos in (("first_snapshot",2),("measured_prefix",3))}
    folds=[]; covered=np.zeros(len(y),dtype=int)
    for i in range(5):
        test=group==i; cal=group==(i+1)%5; train=~(test|cal)
        masks=(train,cal,test)
        require(all(m.any() and len(set(y[m]))==2 for m in masks),"empty or single class role")
        require(all(not set(owners[a])&set(owners[b]) for j,a in enumerate(masks) for b in masks[j+1:]),"owner leakage")
        covered+=test.astype(int)
        fold={"test_fold":i,"calibration_fold":(i+1)%5,
              "roles":{name:{"n":int(m.sum()),"positive":int(y[m].sum()),"owner_count":len(set(owners[m]))}
                       for name,m in zip(("train","calibration","test"),masks)},"models":{}}
        for name,x in vectors.items():
            model=make_pipeline(StandardScaler(),LogisticRegression(C=1,solver="lbfgs",max_iter=1000))
            model.fit(x[train],y[train])
            require(int(model[-1].n_iter_.max())<1000,"fit iteration limit")
            pc=model.predict_proba(x[cal])[:,1]
            threshold,cal_result,budget=choose_threshold(y[cal],pc)
            # Only now evaluate scores on held-out test.
            pt=model.predict_proba(x[test])[:,1]
            fold["models"][name]={"threshold":threshold,"calibration_negative_budget":budget,
                "calibration":cal_result,"test_at_fixed_half":operating_point(y[test],pt,.5),
                "test_at_calibrated_threshold":operating_point(y[test],pt,threshold),
                "test_score_metrics_at_half":metrics(y[test],pt)}
        folds.append(fold)
    require(np.all(covered==1),"test coverage")
    summary={}
    for name in vectors:
        rows=[f["models"][name] for f in folds]
        summary[name]={key:summarize([m[key] for m in rows])
                       for key in ("calibration","test_at_fixed_half","test_at_calibrated_threshold")}
        summary[name]["mean_test_auc"]=float(np.mean([m["test_score_metrics_at_half"]["roc_auc"] for m in rows]))
        summary[name]["threshold_min"]=min(m["threshold"] for m in rows)
        summary[name]["threshold_max"]=max(m["threshold"] for m in rows)
    return {"folds":folds,"summary":summary}

def main():
    synthetic_checks();check_threshold()
    with tempfile.TemporaryDirectory(prefix="autosun-threshold-") as tmp:
        p=Path(tmp)/"processed_data.xlsx"; readme=Path(tmp)/"Readme.txt"
        download(p.name,p);download(readme.name,readme)
        with zipfile.ZipFile(p) as z:require(z.testzip() is None,"CRC")
        clean=read_groups(p)
        owners=sorted({k[0] for k in clean},key=lambda o:(hashlib.sha256(("healthcar-autosun-owner-v1:"+o).encode()).hexdigest(),o))
        require(len(owners)==25,"owner cohort parity")
        owner_fold={o:i%5 for i,o in enumerate(owners)}
        results={}
        for landmark in LANDMARKS:
            records=[]
            for (owner,_),g in clean.items():
                if g["maxs"]<landmark*60:continue
                x=prefix(g["points"],landmark)
                if x is not None:records.append((owner,next(iter(g["labels"])),*x))
            require((len(records),sum(r[1] for r in records))==EXPECTED_PREFIX[landmark],"prefix parity")
            results[str(landmark)]={"n":len(records),"positive":sum(r[1] for r in records),**evaluate(records,owner_fold)}
        out={"status":"EXPLORATORY_THRESHOLD_TRANSFER_ONLY","doi":"10.17632/c7gg94tmvz.3",
             "source_sha256":FILES[p.name][2],"readme_sha256":FILES[readme.name][2],"owner_codes":25,
             "landmarks":results,"rule":"lowest threshold strictly above first excluded calibration negative score; ties conservative",
             "calibration_fpr_cap":.1,"numeric_recall_goal":.7,
             "test_previously_exposed":True,"probability_calibration_performed":False,
             "target":"released retrospective mixed binary label","verified_event_time":False,
             "verified_receipt_clock":False,"independent_network_validated":False,
             "charging_b_original_target_validated":False,"model_promoted":False,"raw_data_published":False}
        print(json.dumps(out,sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":
    main()
