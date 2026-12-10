"""Reconstruct archived Thermal as-of grid from four exact source files."""
import argparse, ctypes, hashlib, json, sys, zipfile
from pathlib import Path
import numpy as np,pandas as pd
from read_pinned_thermal_grid import decode_pinned_grid
from read_pinned_charging_grid import _read_column,_thrift,TType,TCompactProtocol,TTransport
PIN='6da89f202900fcab9d2d624ae4fcb34155a7d3c1ea70ad189a22c1a0d254e8b4'
RAW={'CUP2':'e9d8419110ee32a202d1c66c048b850516bf636f587b6ff7401d9cdfcc4f69d2','CUP3':'38efe95854cfcd4014c4b5d96168e7d3d6a419d1daf7a45468772ee14ba38e26','CUP4':'258fad717246e0854ecff706d809749e007c636df7eefe023fbf7db0ea504b59','CUP5':'d3f33e96fd490bbe39bbb7cabd002341a0d289a249e5d5fba3b34235bea1820d'}
SIG={1269:('temp',-40,200,7.5),961:('stator',-20,250,15),4:('speed',0,254,3),15:('ambient',-40,215,30),56:('aux',-20000,20000,3)}
def req(ok,msg):
 if not ok:raise ValueError(msg)
def decode(raw,asset):
 req(hashlib.sha256(raw).hexdigest()==RAW[asset],'raw hash')
 n=int.from_bytes(raw[-8:-4],'little');f=_thrift(TCompactProtocol.TCompactProtocol(TTransport.TMemoryBuffer(raw[-8-n:-8])),TType.STRUCT)
 lib=ctypes.CDLL('libsnappy.so.1');lib.snappy_uncompressed_length.argtypes=(ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p);lib.snappy_uncompress.argtypes=(ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p)
 parts=[];count=0
 for group in f[4]:
  cols=[c[3] for c in group[1]];rows=group[3];req([x[3][0] for x in cols]==[b'vehicle_id',b'time',b'value_id',b'value'],'schema')
  ids=_read_column(raw,cols[0],lib,rows)[1];req(set(ids)=={asset},'asset mismatch');del ids
  v=np.asarray(_read_column(raw,cols[2],lib,rows)[1]);keep=np.isin(v,list(SIG));t=np.asarray(_read_column(raw,cols[1],lib,rows)[1],dtype='int64')[keep];x=np.asarray(_read_column(raw,cols[3],lib,rows)[1],dtype=float)[keep]
  parts.append(pd.DataFrame({'time':pd.to_datetime(t,unit='ns'),'value_id':v[keep],'value':x}));count+=rows
 req(count==f[3],'row count');return pd.concat(parts,ignore_index=True),count

def rebuild(d,asset):
 parts={}
 for sid,(name,lo,hi,ttl) in SIG.items():
  x=d.loc[d.value_id==sid,['time','value']].sort_values('time').dropna(subset=['time']).copy();conf=x.groupby('time').value.nunique(dropna=False);bad=conf[conf>1].index;x=x.drop_duplicates('time',keep='last');x.loc[~np.isfinite(x.value)|~x.value.between(lo,hi)|x.time.isin(bad),'value']=np.nan;parts[name]=x
 temp=parts['temp'];seg=(temp.time.diff().dt.total_seconds().fillna(31)>30).cumsum();frames=[]
 for seq,(_,s) in enumerate(temp.groupby(seg)):
  start=s.time.iloc[0].ceil('10s');end=s.time.iloc[-1].floor('10s')
  if end<start:continue
  g=pd.DataFrame({'time':pd.date_range(start,end,freq='10s')});g['asset_id']=asset;g['session_id']=f'{asset}_{seq:05d}'
  for name,lo,hi,ttl in SIG.values():
   t=parts[name].rename(columns={'time':name+'_source_time','value':name});q=pd.merge_asof(g[['time']],t,left_on='time',right_on=name+'_source_time',direction='backward');age=(q.time-q[name+'_source_time']).dt.total_seconds();g[name]=q[name].where(age.ge(0)&age.le(ttl)&q[name+'_source_time'].ge(s.time.iloc[0]));g[name+'_age_s']=age;g[name+'_source_time']=q[name+'_source_time']
  frames.append(g)
 return pd.concat(frames,ignore_index=True)

def verify(path,asset):
 with Path(path).open('rb') as f:req(hashlib.file_digest(f,'sha256').hexdigest()==PIN,'ZIP hash')
 with zipfile.ZipFile(path) as z:
  p='HealthCar_Thermal/';d,count=decode(z.read(p+'data/raw/'+asset+'.parquet'),asset);ref=decode_pinned_grid(z.read(p+'data/processed/thermal_grid_10s.parquet'))
 print(asset,'decoded',count,'selected',len(d),flush=True)
 g=rebuild(d,asset);r=ref[ref.asset_id==asset];keys=['asset_id','session_id','time'];j=g.merge(r,on=keys,suffixes=('_new','_old'),validate='one_to_one');req(len(j)==len(g)==len(r),'grid inventory')
 for name,*_ in SIG.values():
  for col in (name,name+'_age_s'):
   req(np.allclose(j[col+'_new'],j[col+'_old'],rtol=0,atol=1e-9,equal_nan=True),'grid mismatch '+col)
  col=name+'_source_time';req(j[col+'_new'].equals(j[col+'_old']),'clock mismatch '+col)
 return dict(asset=asset,raw_rows=count,selected_signal_rows=len(d),grid_rows=len(g),sessions=g.session_id.nunique(),matched_columns=15,complete_rows=int(g[[s[0] for s in SIG.values()]].notna().all(axis=1).sum()))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('archive');p.add_argument('asset',choices=RAW);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=verify(a.archive,a.asset);a.output.write_text(json.dumps(r,indent=2)+'\n');print(r,flush=True)
