"""HealthCar telemetry workspace: bounded, stateless monitoring service."""
import csv
import io
import json
import math
import os
import re
import statistics
from replay import load_replay, ReplayUnavailable
from live import live_request
from capacity_ml import model_report, predict, ModelUnavailable
from original_soh import metadata as original_metadata, issue as original_issue, OriginalUnavailable
from original_motor import metadata as motor_metadata, issue as motor_issue, MotorUnavailable
from original_inverter import metadata as inverter_metadata, issue as inverter_issue, InverterUnavailable
from original_thermal import metadata as thermal_metadata, ThermalUnavailable
from original_charging import metadata as charging_metadata, ChargingUnavailable
from pathlib import Path
from workspace import render_workspace
from model_center import catalog, VERSION

ROOT = Path(__file__).resolve().parent
MAX_BODY = 2_000_000
MAX_ROWS = 10_000
CHANNELS = {
    "battery_v": ("Battery", "V", 0, 2000),
    "motor_vibration_rms": ("Motor", "m/s²", 0, 10000),
    "inverter_temp_c": ("Inverter", "°C", -100, 300),
    "coolant_temp_c": ("Thermal", "°C", -100, 300),
    "charging_kw": ("Charging", "kW", -2000, 2000),
}
EVIDENCE = {
    "scope": "Archived source-separated research; no independent field acceptance",
    "studies": 10, "archives": 5, "streams": 18, "source_results": 10957,
    "journal_histories": 22, "battery_v14_recall_pct": [63.33, 62.50, 66.67],
    "charging_retrospective_brier_skill_pct": 7.22,
    "thermal_120s_mae_reduction_pct": 34.1,
    "independent_field_acceptance": False,
}
def require(ok, message):
    if not ok:
        raise ValueError(message)

def number(s):
    require(type(s) in (int, float, str), "Expected numeric measurement")
    x = float(s)
    require(math.isfinite(x), "Non-finite measurement")
    return x

def parse_csv(raw):
    require(isinstance(raw, str) and len(raw) <= MAX_BODY, "CSV too large")
    reader = csv.reader(io.StringIO(raw.lstrip("\ufeff"), newline=""), strict=True)
    header = next(reader, [])
    require(len(header) == len(set(header)) and "t_s" in header, "Unique headers including t_s are required")
    selected = [k for k in CHANNELS if k in header]
    require(bool(selected) and set(header) <= {"t_s", *CHANNELS}, "Use the supported channel headers")
    rows = []
    for line in reader:
        require(len(line) == len(header), "CSV row width differs from header")
        require(len(rows) < MAX_ROWS, "Maximum 10,000 rows")
        d = dict(zip(header, line))
        t = number(d["t_s"])
        require(0 <= t <= 1e9 and (not rows or t > rows[-1][0]), "t_s must be strictly increasing nonnegative seconds")
        vals = {}
        for k in selected:
            v = d[k].strip()
            if v == "":
                vals[k] = None
            else:
                x = number(v)
                lo, hi = CHANNELS[k][2:]
                require(lo <= x <= hi, "Input outside supported numeric envelope for " + k)
                vals[k] = x
        rows.append((t, vals))
    require(bool(rows), "CSV has no measurements")
    return selected, rows

def limits(raw, selected):
    require(isinstance(raw, dict) and set(raw) <= set(selected), "Thresholds must match uploaded channels")
    out = {}
    for k, rule in raw.items():
        require(isinstance(rule, dict) and set(rule) <= {"min", "max"}, "Invalid threshold rule")
        d = {b: number(v) for b,v in rule.items() if v is not None}
        require(not ("min" in d and "max" in d and d["min"] >= d["max"]), "Min must be below max")
        out[k] = d
    return out

def trend(points, last_time):
    # Only use a recent, contiguous, regularly sampled suffix; no trained model.
    if len(points) < 6 or points[-1][0] != last_time:
        return None
    p = points[-12:]
    gaps = [b[0]-a[0] for a,b in zip(p,p[1:])]
    dt = statistics.median(gaps)
    if not (1 <= dt <= 60 and max(gaps) <= 2*dt and p[-1][0]-p[0][0] >= 20):
        return None
    x = [t-p[-1][0] for t,_ in p]
    y = [v for _,v in p]
    mx,my = statistics.mean(x),statistics.mean(y)
    den = sum((a-mx)**2 for a in x)
    slope = sum((a-mx)*(b-my) for a,b in zip(x,y))/den
    return {"horizon_s":120,"estimate":round(my+slope*(120-mx),6),
            "persistence":y[-1],"slope_per_min":round(slope*60,6),
            "method":"Unvalidated local linear trend", "confidence_interval":None}

def analyze(payload):
    require(isinstance(payload, dict) and set(payload) <= {"csv","thresholds"} and "csv" in payload, "Invalid request fields")
    selected,rows = parse_csv(payload["csv"])
    rules = limits(payload.get("thresholds",{}), selected)
    result = {}
    for k in selected:
        p = [(t,d[k]) for t,d in rows if d[k] is not None]
        rule = rules.get(k,{})
        flagged = [(t,v) for t,v in p if ("min" in rule and v < rule["min"]) or ("max" in rule and v > rule["max"])]
        # Downsample display only; never downsample analysis or breach count.
        stride = max(1, math.ceil(len(rows)/400))
        series = [[t,d[k]] for t,d in rows[::stride]]
        if rows[-1][0] != series[-1][0]:
            series.append([rows[-1][0],rows[-1][1][k]])
        last = rows[-1][1][k]
        state = "unavailable" if last is None else "not_configured" if not rule else "review" if (("min" in rule and last < rule["min"]) or ("max" in rule and last > rule["max"])) else "within_user_limits"
        result[k] = {"component":CHANNELS[k][0],"unit":CHANNELS[k][1],"latest":last,
                     "available":len(p),"missing":len(rows)-len(p),"state":state,
                     "min":min((v for _,v in p),default=None),"max":max((v for _,v in p),default=None),
                     "mean":round(statistics.mean(v for _,v in p),6) if p else None,
                     "thresholds":rule,"breach_count":len(flagged),
                     "recent_breaches":[{"t_s":t,"value":v} for t,v in flagged[-20:]],
                     "trend":trend(p,rows[-1][0]),"series":series}
    return {"rows":len(rows),"duration_s":rows[-1][0]-rows[0][0],"channels":result,
            "method":"User-defined limits and descriptive statistics; no fault diagnosis",
            "trained_model_inference":False,"field_validated":False}

def response(start,status,body,content_type):
    start(status,[("Content-Type",content_type),("Content-Length",str(len(body))),
                  ("Cache-Control","no-store"),("X-Content-Type-Options","nosniff"),
                  ("Referrer-Policy","no-referrer"),("X-Frame-Options","DENY"),("Content-Security-Policy","frame-ancestors 'none'; base-uri 'none'; object-src 'none'")])
    return [body]

def json_response(start,status,obj):
    return response(start,status,json.dumps(obj,allow_nan=False).encode(),"application/json; charset=utf-8")

def cloud_config():
    # Explicit activation only after dedicated project and isolation checks.
    url = os.getenv("HEALTHCAR_SUPABASE_URL", "")
    key = os.getenv("HEALTHCAR_SUPABASE_PUBLISHABLE_KEY", "")
    if (os.getenv("HEALTHCAR_CLOUD_ENABLED") == "true"
            and re.fullmatch(r"https://[a-z0-9]{20}\.supabase\.co", url)
            and re.fullmatch(r"sb_publishable_[A-Za-z0-9_-]{10,200}", key)):
        return {"enabled": True, "url": url, "publishable_key": key}
    return {"enabled": False}

def application(environ,start_response):
    path = environ.get("PATH_INFO","/")
    method = environ.get("REQUEST_METHOD","GET")
    if path.startswith("/api/live/"):
        status,data=live_request(environ,CHANNELS)
        return json_response(start_response,status,data)
    if method == "GET":
        if path in ("/driver", "/driver.css", "/driver.js", "/driver-vehicle.webp"):
            filename, mime = {"/driver": ("driver.html", "text/html"),
                              "/driver.css": ("driver.css", "text/css"),
                              "/driver.js": ("driver.js", "application/javascript"),
                              "/driver-vehicle.webp": ("driver-vehicle.webp", "image/webp")}[path]
            return response(start_response, "200 OK", (ROOT/filename).read_bytes(), mime if mime.startswith("image/") else mime+"; charset=utf-8")
        if path == "/":
            return response(start_response,"200 OK",render_workspace(ROOT/"index.html","/"),"text/html; charset=utf-8")
        if path == "/studio.css":
            return response(start_response,"200 OK",(ROOT/"studio.css").read_bytes(),"text/css; charset=utf-8")
        if path == "/workspace.css":
            return response(start_response,"200 OK",(ROOT/"workspace.css").read_bytes(),"text/css; charset=utf-8")
        if path == "/workspace.js":
            return response(start_response,"200 OK",(ROOT/"workspace.js").read_bytes(),"application/javascript; charset=utf-8")
        if path == "/garage.js":
            return response(start_response,"200 OK",(ROOT/"garage.js").read_bytes(),"application/javascript; charset=utf-8")
        if path in ("/predictive.js","/predictive_ui.js"):
            return response(start_response,"200 OK",(ROOT/path[1:]).read_bytes(),"application/javascript; charset=utf-8")
        if path == "/maintenance_assistant.js":
            return response(start_response,"200 OK",(ROOT/"maintenance_assistant.js").read_bytes(),"application/javascript; charset=utf-8")
        if path == "/system_check.js":
            return response(start_response,"200 OK",(ROOT/"system_check.js").read_bytes(),"application/javascript; charset=utf-8")
        if path == "/vehicle_overview.js":
            return response(start_response,"200 OK",(ROOT/"vehicle_overview.js").read_bytes(),"application/javascript; charset=utf-8")
        if path == "/cockpit_alerts.js":
            return response(start_response,"200 OK",(ROOT/"cockpit_alerts.js").read_bytes(),"application/javascript; charset=utf-8")
        if path == "/monitoring_timeline.js":
            return response(start_response,"200 OK",(ROOT/"monitoring_timeline.js").read_bytes(),"application/javascript; charset=utf-8")
        if path == "/cockpit_live.js":
            return response(start_response,"200 OK",(ROOT/"cockpit_live.js").read_bytes(),"application/javascript; charset=utf-8")
        if path == "/technical_map.js":
            return response(start_response,"200 OK",(ROOT/"technical_map.js").read_bytes(),"application/javascript; charset=utf-8")
        if path == "/component_geometry.js":
            return response(start_response,"200 OK",(ROOT/"component_geometry.js").read_bytes(),"application/javascript; charset=utf-8")
        if path == "/cockpit_geometry.js":
            return response(start_response,"200 OK",(ROOT/"cockpit_geometry.js").read_bytes(),"application/javascript; charset=utf-8")
        if path == "/cockpit_webgl.js":
            return response(start_response,"200 OK",(ROOT/"cockpit_webgl.js").read_bytes(),"application/javascript; charset=utf-8")
        if path == "/cockpit3d.js":
            return response(start_response,"200 OK",(ROOT/"cockpit3d.js").read_bytes(),"application/javascript; charset=utf-8")
        if path == "/cockpit":
            return response(start_response,"200 OK",(ROOT/"cockpit.html").read_bytes(),"text/html; charset=utf-8")
        if path == "/fleet":
            return response(start_response,"200 OK",render_workspace(ROOT/"fleet.html","/fleet"),"text/html; charset=utf-8")
        if path == "/fleet.js":
            return response(start_response,"200 OK",(ROOT/"fleet.js").read_bytes(),"application/javascript; charset=utf-8")
        if path == "/alerts":
            return response(start_response,"200 OK",render_workspace(ROOT/"alerts.html","/alerts"),"text/html; charset=utf-8")
        if path == "/alerts.js":
            return response(start_response,"200 OK",(ROOT/"alerts.js").read_bytes(),"application/javascript; charset=utf-8")
        if path == "/reports":
            return response(start_response,"200 OK",render_workspace(ROOT/"reports.html","/reports"),"text/html; charset=utf-8")
        if path == "/reports.js":
            return response(start_response,"200 OK",(ROOT/"reports.js").read_bytes(),"application/javascript; charset=utf-8")
        if path == "/models":
            return response(start_response,"200 OK",render_workspace(ROOT/"models.html","/models"),"text/html; charset=utf-8")
        if path == "/api/models":
            return json_response(start_response,"200 OK",catalog())
        if path == "/guide":
            return response(start_response,"200 OK",render_workspace(ROOT/"guide.html","/guide"),"text/html; charset=utf-8")
        if path == "/live":
            return response(start_response,"200 OK",render_workspace(ROOT/"live.html","/live"),"text/html; charset=utf-8")
        if path == "/vehicle":
            return response(start_response,"200 OK",render_workspace(ROOT/"vehicle.html","/vehicle"),"text/html; charset=utf-8")
        if path == "/vehicle.js":
            return response(start_response,"200 OK",(ROOT/"vehicle.js").read_bytes(),"application/javascript; charset=utf-8")
        if path == "/maintenance":
            return response(start_response,"200 OK",render_workspace(ROOT/"maintenance.html","/maintenance"),"text/html; charset=utf-8")
        if path == "/ml":
            return response(start_response,"200 OK",render_workspace(ROOT/"ml.html","/ml"),"text/html; charset=utf-8")
        if path == "/api/ml/charging":
            try:return json_response(start_response,"200 OK",charging_metadata())
            except ChargingUnavailable:return json_response(start_response,"503 Service Unavailable",{"error":"Charging archived evidence unavailable"})
        if path == "/api/ml/thermal":
            try:return json_response(start_response,"200 OK",thermal_metadata())
            except ThermalUnavailable:return json_response(start_response,"503 Service Unavailable",{"error":"Thermal archived evidence unavailable"})
        if path == "/api/ml/inverter":
            try:return json_response(start_response,"200 OK",inverter_metadata())
            except InverterUnavailable:return json_response(start_response,"503 Service Unavailable",{"error":"Inverter evidence unavailable"})
        if path == "/api/ml/motor":
            try:return json_response(start_response,"200 OK",motor_metadata())
            except MotorUnavailable:return json_response(start_response,"503 Service Unavailable",{"error":"Original motor fold unavailable"})
        if path == "/api/ml/original":
            try:
                return json_response(start_response,"200 OK",original_metadata())
            except OriginalUnavailable:
                return json_response(start_response,"503 Service Unavailable",{"error":"Original fold unavailable"})
        if path == "/api/ml/model":
            try:
                return json_response(start_response,"200 OK",model_report())
            except ModelUnavailable:
                return json_response(start_response,"503 Service Unavailable",{"error":"Model unavailable"})
        if path == "/replay":
            return response(start_response,"200 OK",render_workspace(ROOT/"replay.html","/replay"),"text/html; charset=utf-8")
        if path == "/api/replay":
            try:
                return json_response(start_response,"200 OK",load_replay())
            except ReplayUnavailable:
                return json_response(start_response,"503 Service Unavailable",{"error":"Archived evidence unavailable or integrity check failed."})
        if path == "/account":
            return response(start_response,"200 OK",render_workspace(ROOT/"cloud/account.html","/account"),"text/html; charset=utf-8")
        if path == "/cloud-client.js":
            return response(start_response,"200 OK",(ROOT/"cloud/client.js").read_bytes(),"application/javascript; charset=utf-8")
        if path == "/api/cloud-config":
            return json_response(start_response,"200 OK",cloud_config())
        if path == "/api/health":
            return json_response(start_response,"200 OK",{"status":"ok","service":"healthcar-telemetry","version":VERSION})
        if path == "/api/evidence":
            return json_response(start_response,"200 OK",EVIDENCE)
    if method == "POST" and path == "/api/ml/charging":
        return json_response(start_response,"503 Service Unavailable",{"error":"Original Charging models not provisioned; private local research execution only"})
    if method == "POST" and path == "/api/ml/thermal":
        return json_response(start_response,"503 Service Unavailable",{"error":"Original Thermal models not provisioned; private local research execution only"})
    if method == "POST" and path == "/api/ml/inverter":
        try:
            n=int(environ.get("CONTENT_LENGTH","0"))
            if not 0<n<=4096:return json_response(start_response,"413 Payload Too Large",{"error":"Request size limit"})
            require(environ.get("CONTENT_TYPE","").split(";")[0]=="application/json","Expected JSON")
            return json_response(start_response,"200 OK",inverter_issue(json.loads(environ["wsgi.input"].read(n))))
        except InverterUnavailable:return json_response(start_response,"503 Service Unavailable",{"error":"Verified original inverter bundle unavailable"})
        except (ValueError,TypeError,OverflowError):return json_response(start_response,"400 Bad Request",{"error":"Invalid historical origin"})
    if method == "POST" and path == "/api/ml/motor":
        try:
            n=int(environ.get("CONTENT_LENGTH","0"))
            if not 0<n<=4096:return json_response(start_response,"413 Payload Too Large",{"error":"Request size limit"})
            require(environ.get("CONTENT_TYPE","").split(";")[0]=="application/json","Expected JSON")
            return json_response(start_response,"200 OK",motor_issue(json.loads(environ["wsgi.input"].read(n))))
        except MotorUnavailable:return json_response(start_response,"503 Service Unavailable",{"error":"Original motor fold unavailable"})
        except (ValueError,TypeError,OverflowError):return json_response(start_response,"400 Bad Request",{"error":"Invalid historical origin"})
    if method == "POST" and path == "/api/ml/original":
        try:
            n=int(environ.get("CONTENT_LENGTH","0"))
            if not 0<n<=4096:
                return json_response(start_response,"413 Payload Too Large",{"error":"Request size limit"})
            require(environ.get("CONTENT_TYPE","").split(";")[0]=="application/json","Expected JSON")
            return json_response(start_response,"200 OK",original_issue(json.loads(environ["wsgi.input"].read(n))))
        except OriginalUnavailable:
            return json_response(start_response,"503 Service Unavailable",{"error":"Original fold unavailable"})
        except (ValueError,TypeError,OverflowError):
            return json_response(start_response,"400 Bad Request",{"error":"Invalid historical origin or horizon"})
    if method == "POST" and path == "/api/ml/predict":
        try:
            n = int(environ.get("CONTENT_LENGTH","0"))
            if not 0 < n <= 4096:
                return json_response(start_response,"413 Payload Too Large",{"error":"Request size limit"})
            require(environ.get("CONTENT_TYPE","").split(";")[0]=="application/json","Expected JSON")
            return json_response(start_response,"200 OK",predict(json.loads(environ["wsgi.input"].read(n))))
        except ModelUnavailable:
            return json_response(start_response,"503 Service Unavailable",{"error":"Model unavailable"})
        except (ValueError,TypeError,OverflowError):
            return json_response(start_response,"400 Bad Request",{"error":"Invalid laboratory capacity history or unsupported measurement context"})
    if method == "POST" and path == "/api/analyze":
        try:
            n = int(environ.get("CONTENT_LENGTH","0"))
            if not 0 < n <= MAX_BODY:
                return json_response(start_response,"413 Payload Too Large",{"error":"Request must be 1–2,000,000 bytes"})
            require(environ.get("CONTENT_TYPE","").split(";")[0] == "application/json","Expected application/json")
            data = json.loads(environ["wsgi.input"].read(n))
            return json_response(start_response,"200 OK",analyze(data))
        except (ValueError,TypeError,csv.Error,OverflowError):
            # No raw measurements or customer data in logs or errors.
            return json_response(start_response,"400 Bad Request",{"error":"Invalid CSV or limits. Check headers, row width, increasing time, finite values and bounds."})
    return json_response(start_response,"404 Not Found",{"error":"Not found"})
