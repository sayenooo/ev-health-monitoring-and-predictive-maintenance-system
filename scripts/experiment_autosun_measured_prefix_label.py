"""Exploratory Autosun measured-prefix binary-label study, NOT Charging B target validation."""
import collections
import hashlib
import json
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import openpyxl
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score, confusion_matrix
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from audit_autosun_prefix_feasibility import (
    FILES, EXPECTED, SIGNALS, LANDMARKS, require, download, clock, finite
)

EXPECTED_PREFIX = {5: (20455, 1164), 10: (19470, 859), 15: (18481, 699)}

def prefix(points, landmark):
    # Eligibility here checks signal availability by the released sample clock only.
    # Full-session eligibility and labels are handled separately and retrospectively.
    rows = sorted((t, v) for t, v in points.items() if 0 <= t <= landmark*60)
    times = [t for t, _ in rows]
    if (len(times) < 3 or times[0] > 120 or landmark*60-times[-1] > 120
            or max(b-a for a,b in zip(times,times[1:])) > 120):
        return None
    a = np.asarray([v for _, v in rows], dtype=float)
    require(a.shape == (len(rows), len(SIGNALS)) and np.isfinite(a).all(), "prefix shape/finite")
    first = a[0]
    # Only measurements at or before the landmark; no totals or endpoint variables.
    expanded = np.concatenate([first, a[-1], a.mean(axis=0), a.std(axis=0), a[-1]-first])
    require(np.isfinite(expanded).all(), "nonfinite derived feature")
    return first.tolist(), expanded.tolist()

def synthetic_checks():
    x = {0:(1,2,3,4),60:(2,3,4,5),120:(3,4,5,6),180:(4,5,6,7),
         240:(5,6,7,8),300:(6,7,8,9)}
    before = prefix(x,5)
    require(before is not None, "synthetic prefix")
    require(prefix({**x,301:(999,999,999,999),900:(-999,-999,-999,-999)},5)==before,
            "future sample changed features")
    require(prefix({0:x[0],60:x[60],120:x[120]},5) is None,"stale prefix accepted")
    require(prefix({0:x[0],180:x[180],300:x[300]},5) is None,"gap accepted")
    require(prefix({240:x[240],300:x[300]},5) is None,"insufficient samples accepted")

def read_groups(path):
    groups = {}
    count = 0
    wb=openpyxl.load_workbook(path,read_only=True,data_only=True)
    for ws in wb:
        it=ws.values
        header=[str(v).strip() for v in next(it)]
        require(len(header)==16 and set(header)==EXPECTED,"schema")
        index={k:i for i,k in enumerate(header)}
        for row in it:
            count+=1
            get=lambda k:row[index[k]]
            trans,owner=get("transaction_id"),get("class_judge")
            if trans is None or owner is None:
                continue
            g=groups.setdefault((str(owner),str(trans)),dict(labels=set(),starts=set(),times=set(),bad=False,duplicate=False,maxs=None,points={}))
            lab=get("label")
            g["labels"].add(int(lab) if lab in (0,1,"0","1") else "invalid")
            start,stamp=clock(get("begin_time")),clock(get("end_time"))
            if start is None or stamp is None:
                g["bad"]=True;continue
            g["starts"].add(start)
            try: elapsed=(stamp-start).total_seconds()
            except TypeError:
                g["bad"]=True;continue
            if elapsed<0:
                g["bad"]=True;continue
            if stamp in g["times"]:
                g["duplicate"]=True
            g["times"].add(stamp)
            g["maxs"]=elapsed if g["maxs"] is None else max(g["maxs"],elapsed)
            if elapsed<=max(LANDMARKS)*60 and all(finite(get(k)) for k in SIGNALS):
                g["points"][elapsed]=tuple(float(get(k)) for k in SIGNALS)
        print("SHEET_COMPLETE",ws.title,count,flush=True)
    wb.close()
    require(count==1556000 and len(groups)==31449,"source census parity")
    clean={k:g for k,g in groups.items() if g["labels"] in ({0},{1}) and len(g["starts"])==1 and not g["duplicate"] and not g["bad"] and g["maxs"] is not None}
    require(len(clean)==24914,"strict cohort parity")
    return clean

def metrics(y,p):
    pred=(p>=.5).astype(int)
    tn,fp,fn,tp=confusion_matrix(y,pred,labels=[0,1]).ravel()
    both=len(set(y))==2
    return dict(n=len(y),positive=int(y.sum()),brier=float(brier_score_loss(y,p)),
        roc_auc=float(roc_auc_score(y,p)) if both else None,
        average_precision=float(average_precision_score(y,p)) if both else None,
        tn=int(tn),fp=int(fp),fn=int(fn),tp=int(tp),
        recall=float(tp/(tp+fn)) if tp+fn else None,
        fpr=float(fp/(fp+tn)) if fp+tn else None)

def evaluate(records, owner_fold):
    owners=np.array([r[0] for r in records]); y=np.array([r[1] for r in records],dtype=int)
    vectors={name:np.asarray([r[pos] for r in records],dtype=float) for name,pos in (("first_snapshot",2),("measured_prefix",3))}
    folds=[]
    covered=np.zeros(len(y),dtype=int)
    for fold in range(5):
        test=np.array([owner_fold[o]==fold for o in owners]); train=~test
        require(test.any() and train.any() and len(set(y[train]))==2,"invalid group fold")
        require(not set(owners[test])&set(owners[train]),"source owner overlap")
        covered+=test.astype(int)
        prior=np.full(test.sum(),y[train].mean())
        result={"fold":fold,"train_n":int(train.sum()),"test_n":int(test.sum()),
                "train_positive":int(y[train].sum()),"test_positive":int(y[test].sum()),
                "train_owner_codes":len(set(owners[train])),"test_owner_codes":len(set(owners[test])),
                "models":{"prevalence":metrics(y[test],prior)}}
        for name,x in vectors.items():
            model=make_pipeline(StandardScaler(),LogisticRegression(C=1,solver="lbfgs",max_iter=1000))
            model.fit(x[train],y[train])
            require(int(model[-1].n_iter_.max())<1000,"logistic fit iteration limit")
            p=model.predict_proba(x[test])[:,1]
            result["models"][name]=metrics(y[test],p)
        folds.append(result)
    require(np.all(covered==1),"held-out coverage")
    summary={}
    for name in ("prevalence","first_snapshot","measured_prefix"):
        m=[f["models"][name] for f in folds]
        summary[name]={
            "weighted_brier":sum(x["n"]*x["brier"] for x in m)/len(y),
            "mean_within_fold_auc":float(np.mean([x["roc_auc"] for x in m if x["roc_auc"] is not None])) if any(x["roc_auc"] is not None for x in m) else None,
            "auc_defined_folds":sum(x["roc_auc"] is not None for x in m),
            "mean_within_fold_ap":float(np.mean([x["average_precision"] for x in m if x["average_precision"] is not None])) if any(x["average_precision"] is not None for x in m) else None,
            "confusion":{k:sum(x[k] for x in m) for k in ("tn","fp","fn","tp")}}
    baseline=summary["prevalence"]["weighted_brier"]
    first=summary["first_snapshot"]["weighted_brier"]
    for x in summary.values():
        x["relative_brier_skill_vs_prevalence"]=1-x["weighted_brier"]/baseline
    return {"folds":folds,"summary":summary,"prefix_brier_skill_vs_first_snapshot":1-summary["measured_prefix"]["weighted_brier"]/first}

def main():
    synthetic_checks()
    with tempfile.TemporaryDirectory(prefix="autosun-prefix-exploratory-") as tmp:
        p=Path(tmp)/"processed_data.xlsx"
        readme=Path(tmp)/"Readme.txt"
        download(p.name,p);download(readme.name,readme)
        with zipfile.ZipFile(p) as z:require(z.testzip() is None,"CRC")
        clean=read_groups(p)
        owners=sorted({k[0] for k in clean},key=lambda o:(hashlib.sha256(("healthcar-autosun-owner-v1:"+o).encode()).hexdigest(),o))
        owner_fold={o:i%5 for i,o in enumerate(owners)}
        results={}
        for landmark in LANDMARKS:
            records=[]
            for (owner,_),g in clean.items():
                if g["maxs"]<landmark*60:continue
                x=prefix(g["points"],landmark)
                if x is not None:
                    records.append((owner,next(iter(g["labels"])),*x))
            require((len(records),sum(r[1] for r in records))==EXPECTED_PREFIX[landmark],"published strict prefix parity")
            results[str(landmark)]={"n":len(records),"positive":sum(r[1] for r in records),**evaluate(records,owner_fold)}
        out={"status":"EXPLORATORY_RELEASED_BINARY_LABEL_ONLY","doi":"10.17632/c7gg94tmvz.3",
            "source_sha256":FILES[p.name][2],"readme_sha256":FILES[readme.name][2],
            "source_rows":1556000,"strict_sessions":24914,"source_owner_codes_in_strict_cohort":len(owners),
            "landmarks":results,"prefix_signal_fields":SIGNALS,"feature_dimension":20,
            "grouping":"released owner codes, not verified physical station or vehicle identity",
            "eligibility":"retrospective full-session clean clocks and observed-through-landmark",
            "target":"provider binary session label, not future technical termination",
            "actual_receipt_clocks_verified":False,"incident_time_verified":False,
            "independent_network_validated":False,"charging_b_original_target_validated":False,
            "model_promoted":False,"raw_data_published":False,"per_session_predictions_published":False}
        print(json.dumps(out,sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":
    main()
