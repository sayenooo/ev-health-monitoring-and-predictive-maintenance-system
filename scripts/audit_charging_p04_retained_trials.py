"""P0.4 Charging A: pinned retained trial groups and independent causal feature arithmetic.
Does not fit a model or claim independent EV/EVSE identity.
"""
import argparse,hashlib,json,shutil,subprocess,sys,tempfile
from pathlib import Path
from collections import Counter
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
COMP=ROOT/"components/charging"

def require(ok,message):
    if not ok: raise ValueError(message)

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def independent_samples(grid):
    records=[]
    for trial,s in grid.groupby("trial_id",sort=True):
        s=s.sort_values("time_s")
        t=s.time_s.to_numpy(float);a=s.current.to_numpy(float);v=s.voltage.to_numpy(float)
        st=s.current_source_s.to_numpy(float)
        require(len(t)==len(np.unique(t)),"duplicate trial clock")
        for i in range(5,len(s)-1):
            aa=a[i-5:i+1];vv=v[i-5:i+1]
            if not (np.isfinite(aa).all() and np.isfinite(vv).all() and np.isfinite(a[i+1])):continue
            if not np.allclose(np.diff(t[i-5:i+2]),.1,rtol=0,atol=1e-9):continue
            require(st[i+1]>t[i],"label is not future")
            records.append((trial,t[i],a[i],v[i],a[i-1],a[i-3],a[i-5],
                            (a[i]-a[i-5])/.5,float(np.std(aa)),v[i]-v[i-5],a[i+1],t[i+1],st[i+1]))
    return pd.DataFrame(records,columns=["trial_id","time_s","current","voltage","current_lag1","current_lag3","current_lag5","current_slope_05s","current_std_06","voltage_delta_05s","truth","target_time_s","target_source_s"])

def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    frozen=json.loads((COMP/"reference/runtime_sources.json").read_text());pins=frozen["files_sha256"];trials=frozen["trials"]
    with tempfile.TemporaryDirectory(prefix="charging-p04-") as tmp:
        w=Path(tmp)
        for d in ("scripts","data"):shutil.copytree(COMP/d,w/d)
        shutil.copy2(COMP/"monitoring_protocol.json",w/"monitoring_protocol.json")
        for rel in ("monitoring_protocol.json","data/source_manifest.json"):require(sha(w/rel)==pins[rel],"protocol/source pin")
        for name in ("fetch_sources.py","audit_and_prepare.py"):
            subprocess.run([sys.executable,str(w/"scripts"/name)],check=True)
        rel="data/processed/charging_grid_100ms.parquet"
        require(sha(w/rel)==pins[rel],"grid pin")
        inv=pd.read_csv(w/"results/raw_file_audit.csv")
        require(len(inv)==313 and not inv.trial_id.duplicated().any(),"source inventory")
        m=inv[inv.trial_id.isin(trials)].copy();require(len(m)==len(trials)==238,"retained trial inventory")
        m["fold"]=m.trial_id.map(lambda x:trials[x]["fold"])
        for row in m.itertuples():
            pin=trials[row.trial_id]
            require(row.path==pin["path"] and row.sha256==pin["sha256"],"trial source identity")
            require(sha(w/row.path)==pin["sha256"],"trial byte hash")
        require(not m.core_fingerprint.duplicated().any(),"retained repeated core")
        raw=pd.read_parquet(w/rel)
        grid=raw[raw.trial_id.isin(trials)].copy()
        for name in ("current","voltage"):
            valid=grid[name].notna()
            age=grid.time_s-grid[name+"_source_s"]
            require(age[valid].between(0,.05).all(),"future/stale "+name)
            require(np.allclose(age[valid],grid.loc[valid,name+"_age_s"],atol=1e-9,rtol=0),"clock mismatch")
        observed=independent_samples(grid)
        sys.path.insert(0,str(w/"scripts"))
        import run_monitoring as original
        original.O.mkdir(parents=True,exist_ok=True)
        g=grid.merge(m[["trial_id","category","fold","event_start_s","duration_s"]],on="trial_id",validate="many_to_one")
        expected=original.samples(g)
        cols=original.F+["truth","target_time_s","target_source_s"]
        pair=observed.merge(expected[["trial_id","time_s"]+cols],on=["trial_id","time_s"],suffixes=("_independent","_original"),validate="one_to_one")
        require(len(pair)==len(observed)==len(expected),"sample inventory mismatch")
        errors={}
        for c in cols:
            x=pair[c+"_independent"].to_numpy();y=pair[c+"_original"].to_numpy()
            require(np.allclose(x,y,rtol=0,atol=1e-9),"feature/target mismatch "+c)
            errors[c]=float(np.max(np.abs(x-y))) if len(x) else 0.
        # Exact dynamic 6-snapshot windows; count constant windows separately.
        patterns={};constant=0;total=0
        for trial,s in grid.groupby("trial_id",sort=True):
            f=trials[trial]["fold"];x=s.sort_values("time_s")[["current","voltage"]].to_numpy(dtype="<f8",copy=True)
            for i in range(max(0,len(x)-5)):
                z=x[i:i+6]
                if not np.isfinite(z).all():continue
                total+=1
                if np.all(z==z[0]):constant+=1;continue
                patterns.setdefault(z.tobytes(),set()).add(f)
        cross=sum(len(v)>1 for v in patterns.values())
        result=dict(source_sha256=pins[rel],raw_trials=len(inv),retained_trials=len(m),trial_counts_by_fold={str(k):int(v) for k,v in m.fold.value_counts().sort_index().items()},
            retained_duplicate_core_fingerprints=int(m.core_fingerprint.duplicated().sum()),
            reconstructed_samples=len(pair),feature_values_checked=len(pair)*len(original.F),feature_target_max_abs_error=errors,
            complete_six_snapshot_windows=total,constant_windows_excluded=constant,distinct_dynamic_window_patterns=len(patterns),cross_fold_exact_dynamic_patterns=cross,
            archived_condition_manifest_verified=False,actual_fitted_membership_attested=False,physical_ev_evse_identity_verified=False,
            upstream_interpolation_resolved=False,scientific_acceptance=False,models_retrained=False,
            scope="retained pinned trial identities and independently reconstructed arithmetic; exact dynamic window matches are screening flags, not proof of same physical EV")
        with a.output.open("x") as f:json.dump(result,f,indent=2,allow_nan=False)
        print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__":main()
