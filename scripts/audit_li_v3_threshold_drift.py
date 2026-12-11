"""Secondary descriptive shift audit. Reproduce previous threshold metrics; never retune."""
import json
from pathlib import Path
import numpy as np
from scipy.stats import ks_2samp,wasserstein_distance
from audit_li_v3_snapshot_detection import load,FEATURES,SHA,N,threshold,counts,check

def distribution(x):
    q=np.quantile(x,[0,.25,.5,.75,.9,.95,1])
    return dict(zip(("min","q25","median","q75","q90","q95","max"),map(float,q)))

def main():
    check()
    x,labels,_=load()
    y=(labels!=0).any(axis=1)
    assert len(y)==N and y.sum()==2236 and (~y).sum()==1171
    prior=json.loads((Path(__file__).resolve().parents[1]/"reports/p01_li_v3_snapshot_detection_20261212.json").read_text())
    blocks=np.array_split(np.arange(N),5)
    scores=x.max(axis=1)
    results={}
    for j,name in enumerate(FEATURES):
        s=scores[:,j]
        rows=[]
        for i,test in enumerate(blocks):
            cal=np.concatenate([b for k,b in enumerate(blocks) if k!=i])
            assert not np.intersect1d(cal,test).size
            cn=s[cal[~y[cal]]];tn=s[test[~y[test]]];tp=s[test[y[test]]]
            t=threshold(cn)
            old=prior["folds"][i]["features"][name]
            actual=counts(y[test],s[test]>t)
            assert t==old["threshold"] and all(actual[k]==old[k] for k in ("tp","fp","tn","fn"))
            cf=float(np.mean(cn>t));tf=float(np.mean(tn>t))
            assert cf<=.1
            ks=ks_2samp(cn,tn).statistic
            iqr=float(np.quantile(cn,.75)-np.quantile(cn,.25))
            wd=float(wasserstein_distance(cn,tn))
            rows.append({"block":i+1,"threshold":t,"calibration_normal_count":len(cn),
                "test_normal_count":len(tn),"test_positive_count":len(tp),
                "calibration_normal_distribution":distribution(cn),
                "test_normal_distribution":distribution(tn),"test_positive_distribution":distribution(tp),
                "normal_ks_distance":float(ks),"normal_wasserstein_distance":wd,
                "normal_wasserstein_over_calibration_iqr":wd/iqr if iqr>0 else None,
                "calibration_fpr":cf,"test_fpr":tf,"test_minus_calibration_fpr":tf-cf,
                "test_normal_tie_fraction":float(np.mean(tn==t)),"test_recall":actual["recall"],
                "code_present_recall":{str(code):float(np.mean(s[test][(labels[test]==code).any(axis=1)]>t))
                    if (labels[test]==code).any() else None for code in (1,2,3,4)},
                "code_present_counts":{str(code):int((labels[test]==code).any(axis=1).sum()) for code in (1,2,3,4)}})
        results[name]={"blocks":rows,"threshold_min":min(r["threshold"] for r in rows),
            "threshold_max":max(r["threshold"] for r in rows),
            "max_normal_ks_distance":max(r["normal_ks_distance"] for r in rows),
            "max_test_fpr":max(r["test_fpr"] for r in rows),
            "max_fpr_increase":max(r["test_minus_calibration_fpr"] for r in rows),
            "min_test_recall":min(r["test_recall"] for r in rows)}
    print(json.dumps({"source_sha256":SHA,"snapshot_count":N,"prior_confusion_parity":True,
        "score_results":results,"scope":"secondary retrospective release-order distribution shift",
        "threshold_retuned":False,"physical_vehicle_identity_verified":False,"independent_vehicle_validation":False,
        "fault_onset_verified":False,"model_promoted":False,"raw_data_published":False},sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":main()
