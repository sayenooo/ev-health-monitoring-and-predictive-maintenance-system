"""Frozen v14 development replay, not a fresh independent test. No vehicle scores emitted."""
import argparse, json, math, sys, collections
from pathlib import Path
import numpy as np
import sklearn, pandas, scipy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"components/battery/ev_validation/scripts"))
import strict_calibration_v14 as v14
EXPECTED=[(198,155,13,11,19,.8353174603174605,.6197770719404684,.7538638262322472),
 (49,31,2,6,10,.7736742424242424,.6881286661005865,.7031000797448166),
 (100,83,8,3,6,.945054945054945,.4992360580595875,.7230335454019665)]
def independent(y,s,p):
    y=list(map(int,y));s=list(map(float,s));p=list(map(int,p))
    assert all(math.isfinite(v) for v in s)
    pos=[v for a,v in zip(y,s) if a==1];neg=[v for a,v in zip(y,s) if a==0]
    auc=sum((a>b)+.5*(a==b) for a in pos for b in neg)/(len(pos)*len(neg))
    by=collections.defaultdict(list)
    for a,v in zip(y,s):by[v].append(a)
    tp=fp=0;ap=0.
    for k in sorted(by,reverse=True):
        n=sum(by[k]);tp+=n;fp+=len(by[k])-n
        ap+=n/len(pos)*tp/(tp+fp)
    counts=collections.Counter(zip(y,p))
    return dict(evs=len(y),TN=counts[(0,0)],FP=counts[(0,1)],FN=counts[(1,0)],TP=counts[(1,1)],auc=auc,AP=ap)
def audit():
    orig=v14.metrics;captured=[]
    def wrapper(y,s,p):
        a=orig(y,s,p);b=independent(y,s,p)
        assert all(math.isclose(a[k],v,rel_tol=0,abs_tol=1e-10) for k,v in b.items()),"independent metric mismatch"
        captured.append(b);return a
    v14.metrics=wrapper
    try:
        protocol=json.loads(v14.PROTOCOL.read_text())
        assert protocol["promotion_allowed"] is False and protocol["fresh_independent_cohort"] is False
        result=v14.evaluate(protocol,list(v14.build_plan(protocol,v14.load_roles(protocol))))
    finally:v14.metrics=orig
    assert len(captured)==3 and sum(x["evs"] for x in captured)==347
    comparisons=[]
    for a,expected in zip(result["results"],EXPECTED):
        keys=("evs","TN","FP","FN","TP","auc","AP","partial_auc_fpr010")
        diff={k:a[k]-v for k,v in zip(keys,expected)}
        comparisons.append(dict(brand=a["brand"],matches_all=all(abs(v)<=1e-10 for v in diff.values()),delta=diff,actual=a))
    return dict(status="V14_DEVELOPMENT_REPLAY",replay_matches_historical=all(x["matches_all"] for x in comparisons),
       score_rows=347,independent_auc_ap_confusion_checks=21,comparisons=comparisons,
       inner_fits=result["inner_fits"],final_fits=result["final_fits"],
       environment=dict(numpy=np.__version__,pandas=pandas.__version__,scipy=scipy.__version__,sklearn=sklearn.__version__),
       historical_artifact_member_sha256="69ee6c5afceca3d2d9a6a98e1ba00f5aa12137ac1f63433cc7c36e226434e922",
       per_vehicle_scores_published=False,independent_final_test=False,promotion_allowed=False,scientific_acceptance=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    z=audit()
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print("RECEIPT_JSON="+json.dumps(z,separators=(",",":")),flush=True)
