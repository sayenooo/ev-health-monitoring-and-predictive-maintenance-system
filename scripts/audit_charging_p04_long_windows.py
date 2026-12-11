"""P0.4 Charging A exact multi-length cross-fold window screen.
Screening only: no deduplication, fitting, metric changes or physical identity claim.
"""
import argparse,hashlib,itertools,json,shutil,subprocess,sys,tempfile
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
COMP=ROOT/"components/charging"
LENGTHS=(6,12,30,60,120)

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def require(ok,msg):
    if not ok:raise ValueError(msg)

def screen(grid,trials):
    groups=[]
    for trial,s in grid.groupby("trial_id",sort=True):
        s=s.sort_values("time_s")
        t=s.time_s.to_numpy(float)
        require(len(t)==len(np.unique(t)),"duplicate trial clock")
        x=s[["current","voltage"]].to_numpy(dtype="<f8",copy=True)
        groups.append((trial,trials[trial]["fold"],t,x))
    result=[]
    for length in LENGTHS:
        patterns={};complete=constant=0
        for trial,fold,t,x in groups:
            for i in range(max(0,len(x)-length+1)):
                w=x[i:i+length]
                if not np.isfinite(w).all():continue
                if not np.allclose(np.diff(t[i:i+length]),.1,rtol=0,atol=1e-9):continue
                complete+=1
                if np.all(w==w[0]):constant+=1;continue
                # exact byte equality; no quantization and no absolute clocks
                key=w.tobytes()
                patterns.setdefault(key,set()).add(trial)
        cross=0;pairs=Counter();foldpairs=Counter();affected=set()
        for ids in patterns.values():
            folds=sorted({trials[t]["fold"] for t in ids})
            if len(folds)<2:continue
            cross+=1
            for a,b in itertools.combinations(folds,2):foldpairs[f"{a}-{b}"]+=1
            for a,b in itertools.combinations(sorted(ids),2):
                if trials[a]["fold"]!=trials[b]["fold"]:
                    pairs[(a,b)]+=1;affected.update((a,b))
        result.append(dict(snapshots=length,span_s=(length-1)/10,complete_windows=complete,
            constant_windows_excluded=constant,distinct_dynamic_patterns=len(patterns),
            cross_fold_exact_dynamic_patterns=cross,affected_trials=len(affected),cross_fold_trial_pairs=len(pairs),
            fold_pair_pattern_counts=dict(foldpairs),
            top_trial_pairs=[dict(trial_a=a,trial_b=b,fold_a=trials[a]["fold"],fold_b=trials[b]["fold"],matched_patterns=n)
                for (a,b),n in pairs.most_common(20)]))
        del patterns
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    frozen=json.loads((COMP/"reference/runtime_sources.json").read_text());pins=frozen["files_sha256"];trials=frozen["trials"]
    with tempfile.TemporaryDirectory(prefix="charging-window-") as tmp:
        w=Path(tmp)
        for d in ("scripts","data"):shutil.copytree(COMP/d,w/d)
        shutil.copy2(COMP/"monitoring_protocol.json",w/"monitoring_protocol.json")
        for rel in ("monitoring_protocol.json","data/source_manifest.json"):require(sha(w/rel)==pins[rel],"protocol/source pin")
        for name in ("fetch_sources.py","audit_and_prepare.py"):
            subprocess.run([sys.executable,str(w/"scripts"/name)],check=True)
        rel="data/processed/charging_grid_100ms.parquet"
        require(sha(w/rel)==pins[rel],"grid pin")
        grid=pd.read_parquet(w/rel);grid=grid[grid.trial_id.isin(trials)]
        require(grid.trial_id.nunique()==len(trials)==238,"retained trial inventory")
        results=screen(grid,trials)
        # Reproduce earlier six-snapshot finding before interpreting longer windows.
        require(results[0]["cross_fold_exact_dynamic_patterns"]==5292,"six-window screen mismatch")
        receipt=dict(source_grid_sha256=pins[rel],retained_trials=len(trials),windows=results,
                     scope="exact complete nonconstant current/voltage windows, recorded 100ms grid; overlapping windows are not independent events",
                     physical_identity_verified=False,upstream_interpolation_resolved=False,original_metrics_changed=False,
                     models_retrained=False,scientific_acceptance=False)
        with a.output.open("x") as f:json.dump(receipt,f,indent=2,allow_nan=False)
        print(json.dumps(receipt,indent=2,allow_nan=False))
if __name__=="__main__":main()
