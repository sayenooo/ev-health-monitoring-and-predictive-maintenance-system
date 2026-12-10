"""Original MOTOR-B fold 2, historical PRONOSTIA laboratory indicator only."""
import csv,gzip,math,hashlib,json
from pathlib import Path
from functools import lru_cache
from statistics import mean,pstdev
from original_soh import solve
ROOT=Path(__file__).resolve().parents[1]/"components/motor/results"
SAMPLES=ROOT/"models/B_causal_samples.csv.gz"
REFERENCE=ROOT/"models/B_heldout_forecasts.csv.gz"
FIT=("Bearing1_1","Bearing2_1","Bearing3_1","Bearing2_2")
CAL="Bearing3_2"
TEST="Bearing1_2"
FEATURES=["horizontal_centered_rms","vertical_centered_rms","horizontal_kurtosis","vertical_kurtosis","horizontal_crest_factor","vertical_crest_factor"]+[f"{axis}_log_rms_lag{lag}" for axis in ("horizontal","vertical") for lag in (1,3,5)]+[f"{axis}_log_rms_slope50s" for axis in ("horizontal","vertical")]+[f"{axis}_log_rms_std6" for axis in ("horizontal","vertical")]+["rpm","force_n"]
class MotorUnavailable(RuntimeError):pass
def read(path):
    with gzip.open(path,"rt",encoding="utf-8") as f:return list(csv.DictReader(f))
def vector(row):
    x=[float(row[k]) for k in FEATURES]
    if not all(map(math.isfinite,x)):raise ValueError("Invalid features")
    return x
def fit(rows):
    x=[vector(r) for r in rows];y=[float(r["target_log_rms"]) for r in rows]
    if not all(map(math.isfinite,y)):raise ValueError("Invalid training target")
    n=len(FEATURES);mu=[mean(row[j] for row in x) for j in range(n)];scale=[pstdev(row[j] for row in x) or 1 for j in range(n)]
    z=[[(v-m)/s for v,m,s in zip(row,mu,scale)] for row in x];ym=mean(y)
    a=[[sum(row[i]*row[j] for row in z)+(10 if i==j else 0) for j in range(n)] for i in range(n)]
    b=[sum(row[i]*(v-ym) for row,v in zip(z,y)) for i in range(n)]
    w=solve(a,b)
    return lambda row:max(0,ym+sum(c*(v-m)/s for c,v,m,s in zip(w,vector(row),mu,scale)))
@lru_cache(maxsize=1)
def load():
    try:
        cards=json.loads((ROOT/"motor_task_cards.json").read_text())
        roles=cards[1]["split"][1]
        if tuple(roles["fit"]+roles["tuning"])!=FIT or roles["calibration"]!=[CAL] or roles["test"]!=[TEST]:raise ValueError("Role mismatch")
        rows=read(SAMPLES)
        if set(r["bearing_id"] for r in rows)!=set((*FIT,CAL,TEST)):raise ValueError("Source inventory")
        train=[r for r in rows if r["bearing_id"] in FIT]
        cal=[r for r in rows if r["bearing_id"]==CAL]
        test=[r for r in rows if r["bearing_id"]==TEST]
        model=fit(train)
        res=sorted(abs(float(r["target_log_rms"])-model(r)) for r in cal)
        q=res[min(math.ceil((len(res)+1)*.9),len(res))-1]
        archive={float(r["elapsed_s"]):r for r in read(REFERENCE) if r["fold"]=="2" and r["bearing_id"]==TEST}
        if len(test)!=836 or len(archive)!=len(test):raise ValueError("Parity inventory")
        origins={}
        for r in test:
            t=float(r["elapsed_s"]);a=archive[t];p=model(r)
            if t in origins or float(r["target_time_s"])!=t+300 or float(a["target_time_s"])!=t+300 or a["selected_model"]!="ridge":raise ValueError("Parity identity")
            if max(abs(p-float(a["predicted_log_rms"])),abs(max(0,p-q)-float(a["lower_log"])),abs(p+q-float(a["upper_log"])))>1e-7:raise ValueError("Parity mismatch")
            origins[t]=r
        errors=[abs(float(r["target_log_rms"])-model(r)) for r in test]
        baseline=[abs(float(r["target_log_rms"])-float(r["now_log_rms"])) for r in test]
        report={"study":"MOTOR-B original PRONOSTIA fold 2","fit_and_tuning_bearings":list(FIT),"calibration_bearing":CAL,"heldout_bearing":TEST,"horizon_s":300,"test_windows":len(test),"mae_log":mean(errors),"persistence_mae_log":mean(baseline),"radius_log":q,"empirical_coverage":mean(max(0,model(r)-q)<=float(r["target_log_rms"])<=model(r)+q for r in test),"archive_parity":True,"source_sha256":hashlib.sha256(SAMPLES.read_bytes()).hexdigest(),"reference_sha256":hashlib.sha256(REFERENCE.read_bytes()).hexdigest(),"origins":sorted(origins),"field_validated":False,"qualification":"Accelerated laboratory bearing test. Selected Ridge underperformed persistence on this held-out bearing. Not traction motor failure or RUL."}
        return model,q,origins,report
    except (OSError,ValueError,TypeError,KeyError,IndexError,ZeroDivisionError) as e:raise MotorUnavailable("Motor fold unavailable or parity failed") from e
def metadata():return load()[3]
def issue(payload):
    if not isinstance(payload,dict) or set(payload)!={"origin_s"} or type(payload["origin_s"]) not in (int,float) or not math.isfinite(payload["origin_s"]):raise ValueError("Invalid origin")
    model,q,origins,report=load();t=payload["origin_s"]
    if t not in origins:raise ValueError("Origin not in held-out archive")
    r=origins[t];p=model(r)
    return {"origin_s":t,"target_s":t+300,"observed_rms":math.expm1(float(r["now_log_rms"])),"forecast_rms":math.expm1(p),"lower_rms":math.expm1(max(0,p-q)),"upper_rms":math.expm1(p+q),"unit":"source acceleration RMS","trained_model_inference":True,"archive_parity_verified":True,"field_validated":False,"qualification":report["qualification"]}
