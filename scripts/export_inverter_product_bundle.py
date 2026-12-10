"""Offline export from original SHA-verified trusted package; never accept public uploads.
Requires existing integration dependencies and original package authorization.
Writes only a new local JSON file, never publishes it.
"""
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from verify_inverter_saved_replay import verify_package,SOURCES
import joblib
import pandas as pd
from healthcar.component_results import adapt_result
from verify_battery_saved_replay import assert_result_matches
from inverter_runtime import IGBTSessionRuntime
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--package-root",required=True,type=Path);p.add_argument("--output",required=True,type=Path);a=p.parse_args()
    package=a.package_root.resolve();out=a.output.resolve()
    if out.exists() or out.is_relative_to(package):p.error("Output must be new and outside source package")
    hashes=verify_package(package)
    artifact=joblib.load(package/"results/models/inverter_fold1.joblib")
    selected=artifact["selected_A"]
    if selected["name"]!="ridge" or selected["features"]!=SOURCES["features_A"]:raise ValueError("Selected model mismatch")
    scaler,ridge=selected["model"].steps[0][1],selected["model"].steps[1][1]
    if float(ridge.alpha)!=1:raise ValueError("Ridge alpha mismatch")
    model={"mean":scaler.mean_.tolist(),"scale":scaler.scale_.tolist(),"weights":ridge.coef_.tolist(),"intercept":float(ridge.intercept_)}
    q=float(artifact["q_A"])
    refs={}
    for line in (package/"results/models/inverter_events.jsonl").read_text().splitlines():
        r=adapt_result(json.loads(line))
        if r["identity"]["asset_id"]=="NASA_IGBT_Device2" and r["task"]=="conditional_vce_monitoring":
            key=(r["identity"]["source_id"],r["timing"]["as_of"])
            if key in refs:raise ValueError("Duplicate reference")
            refs[key]=r
    cohort=pd.read_csv(package/"results/modeling_cohort.csv");rows=[]
    for session,g in cohort[cohort.device_id=="Device2"].groupby("session_id",sort=True):
        runtime=IGBTSessionRuntime(device_id="Device2",session_id=session,artifact=artifact)
        for r in g.sort_values("epoch").to_dict("records"):
            ans=runtime.step(dict(r,asset_id="NASA_IGBT_Device2"))["A"]
            expected=refs.pop((ans["identity"]["source_id"],ans["timing"]["as_of"]))
            assert_result_matches(ans,expected)
            x=[float(r[k]) for k in SOURCES["features_A"]]
            pred=model["intercept"]+sum(w*(v-m)/s for w,v,m,s in zip(model["weights"],x,model["mean"],model["scale"]))
            ref=expected["prediction"];interval=ref["interval"]
            if max(abs(pred-ref["value"]),abs(pred-q-interval["lower"]),abs(pred+q-interval["upper"]))>1e-9:raise ValueError("JSON export parity")
            rows.append({"origin_id":len(rows),"features":x,"observed":expected["observation"]["value"],"reference":ref["value"],"lower":interval["lower"],"upper":interval["upper"]})
    if refs or len(rows)!=159:raise ValueError("Unmatched cohort")
    raw=json.dumps({"schema":"healthcar.inverter.ridge.fold1.v1","source_sha256":hashes,"features":SOURCES["features_A"],"model":model,"radius":q,"rows":rows},allow_nan=False,sort_keys=True).encode()
    with out.open("xb") as f:f.write(raw)
    print("159 historical estimates and intervals verified. Local bundle SHA256:",hashlib.sha256(raw).hexdigest())
if __name__=="__main__":main()
