"""Audit retained INL transcription; no original PDF verification or refit."""
import csv,json,math,datetime,argparse,statistics,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/"components/battery/ev_validation/reference/capacity"
PINS={"historical_forecasts.csv":"b19cfd2b15be2e75729a010e834a0841e119bd35","final_capacity_measurements.csv":"83e230f240bb97ec82d3558fba48ae195c475273","historical_summary.json":"c70da8f6860ebcf6fb2b163c71a4fe4d365c6203","frozen_model.json":"0e49a5eda904223e1a216c79da6adeb4b10642a5","historical_protocol.json":"7e63478697bf8adaf2e96c02f6b167ccfe71e8d9"}
def audit():
    for n,p in PINS.items():
        x=(ROOT/n).read_bytes()
        assert hashlib.sha1(f"blob {len(x)}\0".encode()+x).hexdigest()==p,n
    def read(n):
        with (ROOT/n).open() as f:return list(csv.DictReader(f))
    hist=read("historical_forecasts.csv");meas=read("final_capacity_measurements.csv")
    summary=json.loads((ROOT/"historical_summary.json").read_text())
    model=json.loads((ROOT/"frozen_model.json").read_text())
    assert len(hist)==4 and len(meas)==12 and len({x["vin"] for x in hist})==4
    assert model["selected"]["candidate"]==["half_local",.5,False]
    days=lambda a,b:(datetime.date.fromisoformat(b)-datetime.date.fromisoformat(a)).days
    rows=[];checks=0
    def ck(a,b,k):
        nonlocal checks
        assert math.isclose(float(a),float(b),rel_tol=0,abs_tol=1e-10),(k,a,b)
        checks+=1
    for a in hist:
        g=sorted((x for x in meas if x["vin"]==a["vin"]),key=lambda x:x["test_date"])
        assert len(g)==3 and g[1]["test_date"]==a["origin_date"] and g[2]["test_date"]==a["query_date"]
        assert all(x["model"]==a["model"] and x["rated_capacity_ah"]==a["rated_capacity_ah"] for x in g)
        rated=float(a["rated_capacity_ah"]);h=days(g[1]["test_date"],g[2]["test_date"])
        p0,p1,y=(float(x["capacity_ah"]) for x in g)
        pred=p1+.5*(p1-p0)*h/days(g[0]["test_date"],g[1]["test_date"])
        rad=model["q"]*math.sqrt(h/365)*rated/100
        e,ep=abs(pred-y),abs(p1-y);pp,bpp=e/rated*100,ep/rated*100;width=2*rad/rated*100
        vals=dict(horizon_days=h,prediction_ah=pred,observed_ah=y,persistence_ah=p1,error_ah=e,persistence_error_ah=ep,error_pp=pp,persistence_error_pp=bpp,lower_ah=pred-rad,upper_ah=pred+rad,full_width_pp=width)
        for k,v in vals.items():ck(v,a[k],k)
        covered=pred-rad<=y<=pred+rad
        ck(covered,a["covered"]=="True","coverage")
        rows.append(dict(model=a["model"],horizon_days=h,mae_ah=e,persistence_mae_ah=ep,mae_pp=pp,persistence_mae_pp=bpp,width_pp=width,covered=covered))
    m=lambda k:statistics.mean(x[k] for x in rows)
    metrics=dict(mae_ah=m("mae_ah"),persistence_mae_ah=m("persistence_mae_ah"),macro_mae_pp=m("mae_pp"),persistence_macro_mae_pp=m("persistence_mae_pp"),coverage=m("covered"),mean_full_width_pp=m("width_pp"),max_full_width_pp=max(x["width_pp"] for x in rows),per_vehicle_improved=sum(x["mae_ah"]<x["persistence_mae_ah"] for x in rows))
    metrics["improvement_fraction"]=1-metrics["mae_ah"]/metrics["persistence_mae_ah"]
    metrics["macro_improvement_fraction"]=1-metrics["macro_mae_pp"]/metrics["persistence_macro_mae_pp"]
    for k,v in metrics.items():ck(v,summary[k],k)
    return dict(status="PASS_SCOPED",numeric_checks=checks,measurements=12,forecasts=4,metrics=metrics,per_model=rows,source_blobs=PINS,original_pdfs_reverified=False,model_refit=False,scientific_acceptance=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    z=audit()
    with a.output.open("x") as f:json.dump(z,f,indent=2,allow_nan=False)
    print("RECEIPT_JSON="+json.dumps(z,separators=(",",":")),flush=True)
