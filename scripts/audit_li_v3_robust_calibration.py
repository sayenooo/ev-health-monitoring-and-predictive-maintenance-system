"""Exploratory fixed calibration sensitivity and worst-training-block policy."""
import json
from pathlib import Path
import numpy as np
from sklearn.metrics import roc_auc_score, average_precision_score
from audit_li_v3_hybrid_detector import STATIC, DYNAMIC, scale_from_normal, fusion, guards
from audit_li_v3_snapshot_detection import load, FEATURES, SHA, N, counts, threshold

# Exact rational budgets; no selection from held-out observations.
BUDGETS = ((1, 10), (3, 40), (1, 20))
MODES = ("pooled", "worst_training_block")

def budget_cutoff(values, num, den):
    values = np.sort(np.asarray(values, dtype=float))
    if not len(values) or not np.isfinite(values).all():
        raise ValueError("invalid calibration subset")
    return float(values[len(values)-1-(len(values)*num//den)])

def policy_cutoff(s, groups, mode, num, den):
    if mode == "pooled":
        return budget_cutoff(s[np.concatenate(groups)], num, den)
    if mode == "worst_training_block":
        return max(budget_cutoff(s[g], num, den) for g in groups)
    raise ValueError(mode)

def selftest():
    guards()
    x = np.arange(40, dtype=float)
    groups = [np.arange(20), np.arange(20,40)]
    assert budget_cutoff(x,1,10) == threshold(x)
    assert policy_cutoff(x,groups,"worst_training_block",1,10) == 37
    assert policy_cutoff(x,groups,"worst_training_block",1,20) == 38
    assert budget_cutoff(np.ones(12),1,10)==1
    # Changes to held-out values cannot influence the cutoff.
    z = np.r_[x, 500.]
    t = policy_cutoff(z,groups,"worst_training_block",1,10)
    z[-1] = -500.
    assert t == policy_cutoff(z,groups,"worst_training_block",1,10)

def main():
    selftest()
    x, labels, _ = load()
    y = (labels!=0).any(axis=1)
    assert len(y)==N and y.sum()==2236 and (~y).sum()==1171
    blocks = np.array_split(np.arange(N),5)
    scores = x.max(axis=1)
    cols = [FEATURES.index(k) for k in STATIC+DYNAMIC]
    prior = json.loads((Path(__file__).resolve().parents[1] /
        "reports/p01_li_v3_hybrid_detector_20261212.json").read_text())
    assert prior["source_sha256"]==SHA
    folds=[]
    parity=0
    for i,test in enumerate(blocks):
        train_groups=[b[~y[b]] for j,b in enumerate(blocks) if j!=i]
        normal=np.concatenate(train_groups)
        assert not np.intersect1d(normal,test).size
        med,scale=scale_from_normal(scores[normal][:,cols])
        s=fusion(scores[:,cols],med,scale)["hybrid_max"]
        yt=y[test]
        assert np.unique(yt).size==2
        auc=float(roc_auc_score(yt,s[test]))
        ap=float(average_precision_score(yt,s[test]))
        methods={}
        for num,den in BUDGETS:
            for mode in MODES:
                name=f"{mode}_{num}_{den}"
                t=policy_cutoff(s,train_groups,mode,num,den)
                pred=s[test]>t
                c=counts(yt,pred)
                groups=[{"n":len(g),"fp":int((s[g]>t).sum())} for g in train_groups]
                if mode=="worst_training_block":
                    assert all(g["fp"]<=g["n"]*num//den for g in groups)
                fp=sum(g["fp"] for g in groups)
                assert fp<=len(normal)*num//den
                c.update(threshold=t, budget=num/den, calibration_n=len(normal),
                    calibration_fp=fp, calibration_fpr=fp/len(normal),
                    calibration_groups=groups, roc_auc=auc, average_precision=ap,
                    code_present={})
                for k in (1,2,3,4):
                    mask=(labels[test]==k).any(axis=1)
                    n=int(mask.sum());d=int((pred&mask).sum())
                    c["code_present"][str(k)]={"n":n,"detected":d,"recall":d/n if n else None}
                if mode=="pooled" and (num,den)==(1,10):
                    old=prior["folds"][i]["methods"]["hybrid_max"]
                    assert all(c[k]==old[k] for k in ("threshold","tp","fp","tn","fn"))
                    assert c["roc_auc"]==old["roc_auc"]
                    parity+=1
                methods[name]=c
        folds.append({"block":i+1,"test_n":len(test),"methods":methods})
    summary={}
    for name in folds[0]["methods"]:
        rows=[f["methods"][name] for f in folds]
        v={k:sum(row[k] for row in rows) for k in ("tp","fp","tn","fn")}
        assert v["tp"]+v["fn"]==2236 and v["fp"]+v["tn"]==1171
        v.update(recall=v["tp"]/2236,fpr=v["fp"]/1171,
            precision=v["tp"]/(v["tp"]+v["fp"]) if v["tp"]+v["fp"] else None,
            mean_within_block_auc=float(np.mean([r["roc_auc"] for r in rows])),
            mean_within_block_ap=float(np.mean([r["average_precision"] for r in rows])),
            min_block_recall=min(r["recall"] for r in rows),
            max_block_fpr=max(r["fpr"] for r in rows),
            blocks_meeting_all_three=sum(r["recall"]>=.7 and r["fpr"]<=.1 and r["roc_auc"]>=.75 for r in rows),
            code_present={})
        for k in ("1","2","3","4"):
            n=sum(r["code_present"][k]["n"] for r in rows)
            d=sum(r["code_present"][k]["detected"] for r in rows)
            v["code_present"][k]={"n":n,"detected":d,"recall":d/n if n else None}
        summary[name]=v
    assert parity==5
    print(json.dumps({"source_sha256":SHA,"snapshot_count":N,
        "folds":folds,"summary":summary,"baseline_parity_blocks":parity,
        "synthetic_guards_passed":True,"test_threshold_retuned":False,
        "scope":"exploratory calibration-policy sensitivity on previously exposed release-order blocks",
        "policy_selected_for_deployment":False,"physical_vehicle_identity_verified":False,
        "independent_vehicle_validation":False,"fault_onset_verified":False,
        "model_promoted":False,"raw_data_published":False},sort_keys=True,allow_nan=False),flush=True)

if __name__=="__main__":
    main()
