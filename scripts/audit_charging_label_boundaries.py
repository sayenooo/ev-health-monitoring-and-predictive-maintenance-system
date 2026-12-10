"""Check frozen session-start features' label maturity and chronological roles."""
import argparse,json,hashlib,sys,zipfile
from pathlib import Path
import pandas as pd
from read_pinned_charging_sessions import decode_pinned_sessions
PIN='9907a93b1be4d515933a3dfa29d66b723b0e67f87a8913b1bd91d998f7ab4160'

def verify(archive):
    with Path(archive).open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=PIN:raise ValueError('archive hash mismatch')
    with zipfile.ZipFile(archive) as z:
        d=decode_pinned_sessions(z.read('HealthCar_Charging/results/session_risk/session_features.parquet'))
    def require(ok,msg):
        if not ok:raise ValueError(msg)
    require(d.row_id.is_unique and len(d)==441072,'session identity')
    end=d.end;start=d.start;horizon=start+pd.Timedelta(minutes=30);available=pd.concat([end,horizon],axis=1).min(axis=1)
    require(end.gt(start).all() and available.eq(d.label_available).all(),'label availability mismatch')
    require(((d.technical_code.eq(1))&end.le(horizon)).astype(int).eq(d.target30).all(),'target mismatch')
    require(d.history_max_end_ns.lt(start.astype('int64')).all(),'history uses future outcome')
    roles=pd.Series('excluded',index=d.index);naive=roles.copy();bounds=[('train','2019-12-31','2021-01-01'),('selection','2021-01-01','2021-04-01'),('calibration','2021-04-01','2021-07-01'),('test','2021-07-01','2022-01-01')];removed={}
    for role,lo,hi in bounds:
        lo,hi=pd.Timestamp(lo),pd.Timestamp(hi);candidate=start.ge(lo)&start.lt(hi);naive.loc[candidate]=role;eligible=candidate&available.lt(hi)&horizon.le(end.max());roles.loc[eligible]=role;removed[role]=int((candidate&~eligible).sum())
    require(roles.eq(d.role).all(),'role assignment mismatch')
    result=dict(rows=len(d),roles={str(k):int(v) for k,v in roles.value_counts().items()},excluded_by_boundary_or_followup=removed,history_clock_checks=len(d),label_maturity_checks=len(d),scope='retained pinned session features; reported end availability assumed, no in-session prefix or real ingestion latency verification')
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=verify(a.archive);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
