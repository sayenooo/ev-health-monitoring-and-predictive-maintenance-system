"""Exploratory condition-aware scoring on exposed PMSM bins, no test-label fitting."""
import argparse
import json
from pathlib import Path
import numpy as np
from sklearn.metrics import roc_auc_score, f1_score, confusion_matrix

LOADS=(0,20,35)
BINS=(500,1000,1500,2000,2500,3500)
METHODS=('raw_imbalance','absolute_range','speed_residual','load_speed_residual','absolute_load_speed_residual')

def evaluate(d):
    rows=[]
    assert d['status']=='PASS_DESCRIPTIVE' and d['matched_bins']==18
    for r in d['records']:
        for b in r['features']['bins']:
            if b['samples']>=10000:
                rows.append((r['load_nm'],r['shorted_turns'],b['speed_low_rpm'],b['imbalance_sub2'],b['imbalance_sub2']*b['rms_sub2']))
    a=np.array(rows,float); g,y,sp,raw,absolute=a.T; y=y.astype(int)
    assert a.shape==(36,5) and len(set(map(tuple,a[:,:3])))==36 and np.isfinite(a).all()
    folds=[]
    for load in LOADS:
        tr=g!=load; te=~tr; healthy=tr&(y==0)
        assert tr.sum()==24 and te.sum()==12
        for method in METHODS:
            v=absolute if method in ('absolute_range','absolute_load_speed_residual') else raw
            score=v.copy(); refs=[]
            if method.endswith('residual'):
                for speed in BINS:
                    m=healthy&(sp==speed); assert m.sum()==2
                    if method=='speed_residual':
                        expected=np.full(len(g),v[m].mean())
                    else:
                        slope,intercept=np.polyfit(g[m],v[m],1)
                        expected=intercept+slope*g
                    score[sp==speed]-=expected[sp==speed]
                    refs.append({'speed_low_rpm':speed,'test_reference':float(expected[te&(sp==speed)][0])})
            # Conservative empirical 10% cap on 12 training healthy bins; ties excluded.
            neg=np.sort(score[healthy])[::-1]; allowed=int(.1*len(neg))
            threshold=float(np.nextafter(neg[allowed],np.inf))
            assert np.count_nonzero(score[healthy]>=threshold)<=allowed
            pred=score[te]>=threshold; yt=y[te]
            tn,fp,fn,tp=map(int,confusion_matrix(yt,pred,labels=[0,1]).ravel())
            folds.append(dict(load_nm=load,method=method,threshold=threshold,train_fp=int(np.count_nonzero(score[healthy]>=threshold)),train_neg=int(healthy.sum()),references=refs,tn=tn,fp=fp,fn=fn,tp=tp,auc=float(roc_auc_score(yt,score[te])),macro_f1=float(f1_score(yt,pred,average='macro',zero_division=0)),predictions=[dict(speed_low_rpm=int(s),state=int(t),score=float(z),prediction=int(p)) for s,t,z,p in zip(sp[te],yt,score[te],pred)]))
    summary={}
    for method in METHODS:
        f=[x for x in folds if x['method']==method]; c={k:sum(x[k] for x in f) for k in ('tn','fp','fn','tp')}
        summary[method]={**c,'recall':c['tp']/18,'fpr':c['fp']/18,'mean_auc':float(np.mean([x['auc'] for x in f])),'mean_macro_f1':float(np.mean([x['macro_f1'] for x in f])),'folds_all_targets':sum(x['tp']/6>=.7 and x['fp']/6<=.1 and x['auc']>=.75 for x in f)}
    return dict(status='PASS_EXPLORATORY',input_rows=36,physical_motors=1,folds=folds,summary=summary,scientific_acceptance=False,model_promoted=False,scope='exposed single-motor bins, training empirical FPR cap not guaranteed on held-out load; linear load extrapolation can fail')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);a=p.parse_args();r=evaluate(json.loads(a.input.read_text()));a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+'\n');print(json.dumps(r['summary'],indent=2))
