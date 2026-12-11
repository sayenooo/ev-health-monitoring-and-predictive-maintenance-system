"""Rebuild frozen Thermal grid and audit declared fold memberships and exact cross-asset windows.
No model fitting, no physical identity or outcome attestation.
"""
import hashlib,json,sys,tempfile,shutil,argparse,itertools
from pathlib import Path
import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
COMP=ROOT/"components/thermal"
VEH=("CUP2","CUP3","CUP4","CUP5")
SIGNALS=("temp","stator","speed","ambient","aux")
FEATURES=(*SIGNALS,"slope","air_delta","motor_delta")
HORIZONS=(10,30,60,120)
EXPECTED={10:51709,30:46704,60:40227,120:30568}

def require(ok,message):
    if not ok: raise ValueError(message)

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def audit(grid):
    d=grid.sort_values(["asset_id","session_id","time"]).copy()
    require(set(d.asset_id)==set(VEH),"asset inventory")
    require(not d.duplicated(["asset_id","session_id","time"]).any(),"duplicate grid key")
    require(d.groupby("session_id").asset_id.nunique().eq(1).all(),"session shared across assets")
    g=d.groupby(["asset_id","session_id"],sort=False)
    require(g.time.diff().dropna().dt.total_seconds().eq(10).all(),"grid gap")
    source_counts={}
    limits=dict(zip(SIGNALS,(7.5,15,3,30,3)))
    for name in SIGNALS:
        valid=d[name].notna()
        age=(d.time-d[name+"_source_time"]).dt.total_seconds()
        require((d.loc[valid,name+"_source_time"].notna()).all(),"missing source clock")
        require(age[valid].between(0,limits[name]).all(),"future/stale "+name)
        require(np.allclose(age[valid],d.loc[valid,name+"_age_s"],rtol=0,atol=1e-6),"source age mismatch "+name)
        source_counts[name]=int(valid.sum())
    d["slope"]=(d.temp-g.temp.shift(3))/30
    for k in (1,2,3):d.loc[g.temp.shift(k).isna(),"slope"]=np.nan
    d["air_delta"]=d.temp-d.ambient
    d["motor_delta"]=d.stator-d.temp
    complete=np.isfinite(d[list(FEATURES)].to_numpy(float)).all(axis=1)
    folds=[]
    for h in HORIZONS:
        ok=complete.copy()
        for k in range(1,h//10+1):
            ok &= (g.temp.shift(-k).notna() & (g.time.shift(-k)-d.time).dt.total_seconds().eq(k*10)).to_numpy()
        e=d.loc[ok].copy()
        require(len(e)==EXPECTED[h],"historical eligible count")
        for i,test in enumerate(VEH):
            role=VEH[(i+1)%4];fit=set(VEH)-{test,role}
            val=e[e.asset_id.eq(role)]
            starts=val.groupby("session_id").time.min()
            require(not starts.duplicated().any(),"ambiguous session ordering")
            ordered=starts.sort_values().index.tolist()
            sel=set(ordered[::2]);cal=set(ordered[1::2])
            masks={"fit":e.asset_id.isin(fit),"selection":e.session_id.isin(sel),"calibration":e.session_id.isin(cal),"test":e.asset_id.eq(test)}
            require(np.sum(np.stack([m.to_numpy() for m in masks.values()]),axis=0).min()==1,"unassigned row")
            require(np.sum(np.stack([m.to_numpy() for m in masks.values()]),axis=0).max()==1,"role overlap")
            counts={k:int(m.sum()) for k,m in masks.items()}
            require(min(counts.values())>0,"empty role")
            folds.append(dict(test=test,horizon_s=h,fit=sorted(fit),selection_calibration_asset=role,counts=counts,selection_sessions=len(sel),calibration_sessions=len(cal),role_overlap=0))
    # Fingerprint exact 12 consecutive complete five-channel rows, excluding
    # absolute clocks and identifiers. Verify matching bytes rather than relying on hashes.
    # This bounded screen cannot detect near matches, shifted values, or missing-channel copies.
    windows={};n=0
    for (asset,session),s in d.groupby(["asset_id","session_id"],sort=False):
        a=s[list(SIGNALS)].to_numpy(dtype="<f8",copy=True)
        for i in range(max(0,len(a)-11)):
            w=a[i:i+12]
            if not np.isfinite(w).all():continue
            n+=1
            raw=w.tobytes()
            windows.setdefault(raw,set()).add(asset)
    cross=[v for v in windows.values() if len(v)>1]
    return dict(grid_rows=len(d),sessions=int(d.session_id.nunique()),source_values_checked=source_counts,
                eligible_by_horizon=EXPECTED,folds=folds,complete_feature_origins=int(complete.sum()),
                exact_12_snapshot_windows=n,distinct_windows=len(windows),cross_asset_exact_window_patterns=len(cross),
                cross_asset_pairs={a+"_"+b:sum(a in s and b in s for s in cross) for a,b in itertools.combinations(VEH,2)},
                actual_fitted_membership_attested=False,archived_role_table_verified=False,physical_identity_verified=False,
                report_receipt_clocks_verified=False,scientific_acceptance=False)

def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    pins=json.loads((COMP/"reference/runtime_sources.json").read_text())["files_sha256"]
    with tempfile.TemporaryDirectory(prefix="thermal-p04-") as tmp:
        w=Path(tmp)
        for name in ("scripts","data"):shutil.copytree(COMP/name,w/name)
        shutil.copy2(COMP/"protocol.json",w/"protocol.json")
        for rel in ("protocol.json","data/source_manifest.json"):require(digest(w/rel)==pins[rel],"source protocol hash")
        (w/"results").mkdir();(w/"data/processed").mkdir(exist_ok=True)
        sys.path.insert(0,str(w/"scripts"))
        import fetch_sources
        import run_thermal
        fetch_sources.main()
        for asset in VEH:
            rel=f"data/raw/{asset}.parquet";require(digest(w/rel)==pins[rel],"raw hash")
        grid=run_thermal.build_data()
        rel="data/processed/thermal_grid_10s.parquet"
        require(digest(w/rel)==pins[rel],"frozen grid mismatch")
        z=audit(grid);z.update(source_grid_sha256=pins[rel],raw_files_verified=4,scope="reconstructed declared roles and exact complete 12-snapshot windows; not original fitted membership or physical independence")
        with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
        print(json.dumps(z,indent=2,allow_nan=False))
if __name__=="__main__":main()
