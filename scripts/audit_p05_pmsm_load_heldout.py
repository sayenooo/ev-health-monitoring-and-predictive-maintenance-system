"""Exploratory load-held-out classification on previously exposed aggregates."""
import argparse
import json
from pathlib import Path
import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import confusion_matrix, balanced_accuracy_score, f1_score, roc_auc_score

FEATURES = ('rms_sub1','rms_sub2','imbalance_sub1','imbalance_sub2','subsystem_rms_difference','phase_sum_rms_sub1','phase_sum_rms_sub2')
LOADS = (0,20,35)
BINS = (500,1000,1500,2000,2500,3500)
MODELS = ('majority','single_imbalance','logistic','random_forest')

def evaluate(d):
    assert d['status']=='PASS_DESCRIPTIVE' and d['matched_bins']==18
    rows=[]
    assert len(d['records'])==6 and {(r['load_nm'],r['shorted_turns']) for r in d['records']}=={(l,s) for l in LOADS for s in (0,1)}
    assert len({r['sha256'] for r in d['records']})==6
    for r in sorted(d['records'],key=lambda r:(r['load_nm'],r['shorted_turns'])):
        bins=[b for b in r['features']['bins'] if b['samples']>=10000]
        assert tuple(b['speed_low_rpm'] for b in bins)==BINS
        for b in bins:
            rows.append((r['load_nm'],r['shorted_turns'],b['speed_low_rpm'],[b[k] for k in FEATURES]))
    g=np.array([r[0] for r in rows]); y=np.array([r[1] for r in rows]); X=np.array([r[3] for r in rows],float)
    assert X.shape==(36,7) and np.isfinite(X).all()
    def metrics(y,p,s):
        tn,fp,fn,tp=map(int,confusion_matrix(y,p,labels=[0,1]).ravel())
        return dict(tn=tn,fp=fp,fn=fn,tp=tp,recall=tp/(tp+fn),fpr=fp/(fp+tn),macro_f1=float(f1_score(y,p,average='macro',zero_division=0)),balanced_accuracy=float(balanced_accuracy_score(y,p)),auc=float(roc_auc_score(y,s)))
    folds=[]
    for load in LOADS:
        tr=g!=load; te=~tr
        assert tr.sum()==24 and te.sum()==12 and not set(g[tr])&set(g[te])
        for name in MODELS:
            threshold=None
            if name=='single_imbalance':
                v=X[tr,3]; u=np.unique(v)
                candidates=np.r_[np.nextafter(u[0],-np.inf),(u[:-1]+u[1:])/2,np.nextafter(u[-1],np.inf)]
                threshold=float(max(candidates,key=lambda t:(balanced_accuracy_score(y[tr],v>=t),t)))
                score=X[te,3]; pred=(score>=threshold).astype(int)
            else:
                model={'majority':DummyClassifier(strategy='most_frequent'),'logistic':make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=2000,random_state=42)),'random_forest':RandomForestClassifier(n_estimators=200,max_depth=3,min_samples_leaf=2,random_state=42,n_jobs=1)}[name]
                model.fit(X[tr],y[tr]);score=model.predict_proba(X[te])[:,1];pred=model.predict(X[te])
            folds.append(dict(load_nm=load,model=name,threshold=threshold,**metrics(y[te],pred,score),predictions=[dict(state=int(y[j]),speed_low_rpm=rows[j][2],prediction=int(p),score=float(s)) for j,p,s in zip(np.flatnonzero(te),pred,score)]))
    summary={}
    for name in MODELS:
        f=[r for r in folds if r['model']==name]
        c={k:sum(r[k] for r in f) for k in ('tn','fp','fn','tp')}
        summary[name]={**c,'recall':c['tp']/18,'fpr':c['fp']/18,**{'mean_'+k:float(np.mean([r[k] for r in f])) for k in ('macro_f1','balanced_accuracy','auc')},'folds_all_targets':sum(r['recall']>=.7 and r['fpr']<=.1 and r['auc']>=.75 for r in f)}
    return dict(status='PASS_EXPLORATORY',rows=36,physical_motors=1,load_folds=3,fit_calls=9,threshold_fits=3,features=list(FEATURES),folds=folds,summary=summary,scientific_acceptance=False,model_promoted=False,scope='previously exposed aggregate bins; no independent motors or prospective validation')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    result=evaluate(json.loads(a.input.read_text()));a.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n');print(json.dumps(result['summary'],indent=2))
