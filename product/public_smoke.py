"""Bounded public release smoke: no persistent user data, no credential output."""
import argparse,json,math,time
from urllib.request import Request,urlopen
from urllib.error import HTTPError
BASE="https://healthcar-telemetry.onrender.com"
def request(path,method="GET",payload=None,key=None,expected=200):
    headers={"Accept":"application/json","User-Agent":"HealthCar-release-smoke/1.0"}
    if payload is not None:headers["Content-Type"]="application/json"
    if key:headers["Authorization"]="Bearer "+key
    data=None if payload is None else json.dumps(payload).encode()
    req=Request(BASE+path,data=data,headers=headers,method=method)
    try:
        with urlopen(req,timeout=90) as res:
            assert res.geturl()==BASE+path,"Unexpected redirect"
            assert res.status==expected,(path,res.status)
            raw=res.read(2_000_001)
            assert len(raw)<=2_000_000,"Response too large"
            return json.loads(raw) if "application/json" in res.headers.get("Content-Type","") else raw
    except HTTPError as exc:
        if exc.code==expected:return None
        raise RuntimeError(f"Unexpected HTTP status {exc.code} for {method}") from None
def run(version,live=False):
    h=request("/api/health");assert h["status"]=="ok" and h["version"]==version,h
    routes=["/","/vehicle","/maintenance","/ml","/replay","/live","/account"]
    if version in ("1.0.0","2.0.0","2.1.0","2.2.0","2.3.0","2.4.0","2.5.0","2.6.0","2.7.0","2.8.0","2.9.0","3.0.0","3.1.0","3.2.0","3.3.0","3.4.0","3.5.0","3.6.0","3.7.0","3.8.0","3.9.0"):routes.append("/guide")
    if version in ("2.0.0","2.1.0","2.2.0","2.3.0","2.4.0","2.5.0","2.6.0","2.7.0","2.8.0","2.9.0","3.0.0","3.1.0","3.2.0","3.3.0","3.4.0","3.5.0","3.6.0","3.7.0","3.8.0","3.9.0"):routes.extend(["/models","/reports","/alerts","/fleet"])
    for p in routes:assert b'class="hc-shell"' in request(p),p
    if version in ("2.1.0","2.2.0","2.3.0","2.4.0","2.5.0","2.6.0","2.7.0","2.8.0","2.9.0","3.0.0","3.1.0","3.2.0","3.3.0","3.4.0","3.5.0","3.6.0","3.7.0","3.8.0","3.9.0"):
        assert b"HealthCar | Vehicle cockpit" in request("/cockpit")
        routes.append("/cockpit")
        if version in ("2.6.0","2.7.0","2.8.0","2.9.0","3.0.0","3.1.0","3.2.0","3.3.0","3.4.0","3.5.0","3.6.0","3.7.0","3.8.0","3.9.0"):assert b"HealthCarSystemCheck" in request("/system_check.js")
        if version in ("2.7.0","2.8.0","2.9.0","3.0.0","3.1.0","3.2.0","3.3.0","3.4.0","3.5.0","3.6.0","3.7.0","3.8.0","3.9.0"):assert b"HealthCarPredictive" in request("/predictive.js")
        if version in ("2.8.0","2.9.0","3.0.0","3.1.0","3.2.0","3.3.0","3.4.0","3.5.0","3.6.0","3.7.0","3.8.0","3.9.0"):assert b"HealthCarMaintenanceAssistant" in request("/maintenance_assistant.js")
        if version in ("2.9.0","3.0.0","3.1.0","3.2.0","3.3.0","3.4.0","3.5.0","3.6.0","3.7.0","3.8.0","3.9.0"):assert b'id="cockpit-nav"' in request("/cockpit")
        if version in ("3.0.0","3.1.0","3.2.0","3.3.0","3.4.0","3.5.0","3.6.0","3.7.0","3.8.0","3.9.0"):assert b'id="quick-preview"' in request("/cockpit")
        if version in ("3.1.0","3.2.0","3.3.0","3.4.0","3.5.0","3.6.0","3.7.0","3.8.0","3.9.0"):assert b'id="angle-side"' in request("/cockpit")
        if version in ("3.2.0","3.3.0","3.4.0","3.5.0","3.6.0","3.7.0","3.8.0","3.9.0"):assert b'id="motion-toggle"' in request("/cockpit")
        if version in ("3.3.0","3.4.0","3.5.0","3.6.0","3.7.0","3.8.0","3.9.0"):assert b"HealthCarComponentGeometry" in request("/component_geometry.js")
        if version in ("3.4.0","3.5.0","3.6.0","3.7.0","3.8.0","3.9.0"):assert b"HealthCarTechnicalMap" in request("/technical_map.js")
        if version in ("3.5.0","3.6.0","3.7.0","3.8.0","3.9.0"):assert b"HealthCarCockpitLive" in request("/cockpit_live.js")
        if version in ("3.6.0","3.7.0","3.8.0","3.9.0"):assert b"HealthCarTimeline" in request("/monitoring_timeline.js")
        if version in ("3.7.0","3.8.0","3.9.0"):assert b"HealthCarCockpitAlerts" in request("/cockpit_alerts.js")
        if version in ("3.8.0","3.9.0"):assert b"HealthCarOverview" in request("/vehicle_overview.js")
    a=request("/api/analyze","POST",{"csv":"t_s,battery_v,coolant_temp_c\n0,370,30\n10,380,\n20,390,35","thresholds":{"battery_v":{"max":375}}})
    assert a["rows"]==3 and a["channels"]["battery_v"]["breach_count"]==2
    assert a["channels"]["coolant_temp_c"]["missing"]==1 and a["field_validated"] is False
    request("/api/analyze","POST",{"csv":"t_s,battery_v\n0,nan"},expected=400)
    m=request("/api/ml/model");assert m["test_windows"]==122 and m["training_windows"]==474
    pred=request("/api/ml/predict","POST",{"context":"nasa_lab_18650_cell","capacity_ah":[1.81,1.8,1.8,1.79,1.79,1.78]})
    assert pred["trained_model_inference"] is True and abs(pred["estimate_ah"]-1.76104613617)<1e-6
    replay=request("/api/replay");assert replay["summary"]["records"]==15 and replay["new_inference"] is False
    assert request("/api/cloud-config")=={"enabled":False}
    if version in ("2.0.0","2.1.0","2.2.0","2.3.0","2.4.0","2.5.0","2.6.0","2.7.0","2.8.0","2.9.0","3.0.0","3.1.0","3.2.0","3.3.0","3.4.0","3.5.0","3.6.0","3.7.0","3.8.0","3.9.0"):
        registry=request("/api/models")
        assert registry["product_version"]==version and registry["counts"]=={"historical_inference":2,"archive_only":3,"unavailable":0}
        request("/api/ml/inverter","POST",{"origin_id":0},expected=503)
        for p in ("/api/ml/thermal","/api/ml/charging"):
            request(p,"POST",{},expected=503)
        battery=request("/api/ml/original","POST",{"horizon_cycles":5,"origin_cycle":80})
        assert battery["archive_parity_verified"] is True
        motor_meta=request("/api/ml/motor")
        motor=request("/api/ml/motor","POST",{"origin_s":motor_meta["origins"][0]})
        assert motor["archive_parity_verified"] is True
    if version=="3.9.0":
        for route,marker in (("/",b'id="hc-model-grid"'),("/models",b'RECORDED LOCAL VERIFICATION'),("/cockpit",b'id="component-research-card"'),("/alerts",b'id="source-filter"'),("/maintenance",b'id="task-component"'),("/reports",b'id="compare-select"')):
            assert marker in request(route),route
        components={x["id"]:x for x in registry["components"]}
        for k,n in (("thermal",7629),("charging",155841)):
            item=components[k];proof=item["local_verification"]
            assert item["status"]=="archive_only" and proof["rows"]==n
            assert proof["server_inference_verified"] is False and proof["field_validated"] is False
    if live:
        s=request("/api/live/sessions","POST",{"kind":"illustrative"},expected=201)
        path="/api/live/sessions/"+s["session_id"]
        try:
            request(path+"/samples","POST",{"t_s":0,"values":{"battery_v":370}},s["read_key"],403)
            request(path+"/samples","POST",{"t_s":0,"values":{"battery_v":370}},s["write_key"],201)
            v=request(path+"/samples",key=s["read_key"])
            assert v["samples"][0]["values"]=={"battery_v":370}
        finally:
            request(path,"DELETE",key=s["write_key"])
        request(path+"/samples",key=s["read_key"],expected=404)
    print(json.dumps({"version":version,"routes":len(routes),"analysis":"PASS","model":"PASS","replay":"PASS","cloud_disabled":True,"live":"PASS" if live else "NOT_RUN"}))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--version",choices=["1.0.0-rc1","1.0.0","2.0.0","2.1.0","2.2.0","2.3.0","2.4.0","2.5.0","2.6.0","2.7.0","2.8.0","2.9.0","3.0.0","3.1.0","3.2.0","3.3.0","3.4.0","3.5.0","3.6.0","3.7.0","3.8.0","3.9.0"],required=True);p.add_argument("--live",action="store_true");args=p.parse_args();run(args.version,args.live)
