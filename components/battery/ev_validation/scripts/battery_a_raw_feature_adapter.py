"""Research feature adapter for already mapped NC2023-format snippets.
Not a raw BMS mapping, source admission, or production scoring tool.
"""
import hashlib
import heapq
import json
from collections import defaultdict
import numpy as np
from prepare_external import ROOT,SENSORS,snippet_features,aggregate

CHANNELS=tuple(SENSORS)+("timestamp",)
STATS=("mean","std","min","max","q25","median","q75","first","last","delta","mean_abs_diff","std_diff")
NAMES=tuple(f"{p}__{s}__{t}" for p in ("median","iqr","q90") for s in (*SENSORS,"cell_voltage_spread","temperature_spread") for t in STATS)
PIN="2bb1480021026a8be7fec9dabbc8943ea458e8f38591f8edbaf3049c7c819cf2"
MAX_SNIPPETS=256
def require(ok,msg):
    if not ok:raise ValueError(msg)

def names():
    p=ROOT/"data/processed/vehicle_feature_names.json"
    raw=p.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==PIN,"feature names hash")
    n=tuple(json.loads(raw))
    require(n==NAMES and len(n)==324,"feature order")
    return n

def validate(a,columns):
    require(tuple(columns)==CHANNELS,"incompatible channels/order")
    require(isinstance(a,np.ndarray) and a.shape==(128,8) and a.dtype.kind in "fiu","invalid shape or dtype")
    a=np.asarray(a,dtype=np.float64)
    require(np.isfinite(a).all(),"nonfinite telemetry")
    require(np.all(np.diff(a[:,7])==10),"expected exact 10 second source clock")
    require(np.all(a[:,3]>=a[:,4]) and np.all(a[:,5]>=a[:,6]),"inverted extrema")
    require(np.all((a[:,2]>=0)&(a[:,2]<=100)),"SOC percent contract")
    return a

class FeatureCensus:
    """Local cohort grouping; one pass. Cross-group identical signals removed
    after deterministic sampling, as in original preparation. Not identity proof."""
    def __init__(self,columns):
        require(tuple(columns)==CHANNELS,"incompatible channels/order")
        self.columns=tuple(columns)
        self.heaps=defaultdict(list)
        self.owners={};self.cross=set();self.members=set();self.groups=set()
        self.rejected=defaultdict(int)
    def add(self,group,member,a):
        require(type(group) in (int,str) and type(member) is str and bool(member),"invalid group/member")
        require(member not in self.members,"duplicate member")
        self.members.add(member);self.groups.add(group)
        try:a=validate(a,self.columns)
        except ValueError:
            self.rejected[group]+=1;return
        digest=hashlib.sha256(np.ascontiguousarray(a[:,:7],dtype="<f8").tobytes()).digest()
        owner=self.owners.setdefault(digest,group)
        if owner!=group:self.cross.add(digest)
        rank=int(hashlib.sha256(member.encode()).hexdigest(),16)
        h=self.heaps[group];item=(-rank,member,snippet_features(a),digest)
        if len(h)<MAX_SNIPPETS:heapq.heappush(h,item)
        elif rank < -h[0][0]:heapq.heapreplace(h,item)
    def finish(self):
        n=names();out={}
        for group in self.groups:
            h=self.heaps[group]
            kept=[r for r in h if r[3] not in self.cross]
            # Strictly abstain if any snippet is malformed; no selective
            # deletion of abnormal measurements in a prospective test.
            if self.rejected[group] or not kept:
                out[group]=dict(status="ABSTAIN_INVALID_OR_EMPTY",features=None,selected=len(kept),rejected=self.rejected[group])
                continue
            v=aggregate([r[2] for r in kept])
            require(v.shape==(324,) and np.isfinite(v).all(),"aggregate contract")
            out[group]=dict(status="FEATURE_CONTRACT_ONLY",features=dict(zip(n,map(float,v))),selected=len(kept),rejected=0)
        return out
