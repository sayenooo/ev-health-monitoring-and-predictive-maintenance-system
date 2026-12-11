"""Local-only dispatcher for independent Thermal and Charging research tools."""
import argparse
import os
from wsgiref.simple_server import make_server
from private_charging_api import create_app as charging_app, FEATURE_PATH, HISTORY_PATH
from private_thermal_api import create_app as thermal_app, PATH as THERMAL_PATH

PAGE = b'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>HealthCar | Research Workspace</title><style>
*{box-sizing:border-box}body{margin:0;background:#0b1324;color:#e6edf8;font:16px system-ui,sans-serif}header{border-bottom:1px solid #293b59;padding:24px 5%;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}header strong{font-size:22px}small,p{color:#9aadc9}main{max-width:1050px;margin:auto;padding:42px 20px}h1{font-size:clamp(30px,5vw,48px);margin:0;letter-spacing:-1.5px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:18px;margin:32px 0}.card{border:1px solid #293b59;border-radius:14px;background:#111e34;padding:24px}h2{margin:12px 0;font-size:24px}a{display:inline-block;color:#b9d8ff;padding:10px 0;font-weight:650}.tag{font-size:12px;color:#b9d8ff}.note{border-top:1px solid #293b59;padding-top:18px;font-size:14px;line-height:1.6}
</style></head><body><header><strong>HealthCar</strong><small>LOCAL RESEARCH WORKSPACE</small></header><main><h1>Component intelligence</h1><p>Two original frozen models. Separate evidence domains. One local workspace.</p><div class="grid"><section class="card"><span class="tag">01 / TEMPERATURE FORECAST</span><h2>Thermal Analytics</h2><p>CUP2 road EV snapshots, Random Forest, +120 seconds and empirical interval.</p><a href="/thermal">Open Thermal Analytics</a></section><section class="card"><span class="tag">02 / SESSION RISK</span><h2>Charging Analytics</h2><p>Historical charging-post records, calibrated HistGradientBoosting, 30-minute technical termination probability.</p><a href="/charging">Open Charging Analytics</a></section></div><p class="note">Historical research only. No live vehicle diagnosis or shared physical asset is inferred. Models are SHA-pinned, predictions require a private access token, and the server binds to loopback only. Neither tool establishes independent field validation.</p></main></body></html>'''


def dispatch(thermal, charging):
    def app(env, start):
        path, method = env.get('PATH_INFO'), env.get('REQUEST_METHOD')
        if path == '/' and method == 'GET':
            start('200 OK', [('Content-Type', 'text/html; charset=utf-8'), ('Content-Length', str(len(PAGE))), ('Cache-Control', 'no-store'), ('X-Content-Type-Options', 'nosniff'), ('Content-Security-Policy', "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")])
            return [PAGE]
        if path in ('/thermal', '/charging') and method == 'GET':
            child = thermal if path == '/thermal' else charging
            return child(dict(env, PATH_INFO='/'), start)
        if path == THERMAL_PATH:
            return thermal(env, start)
        if path in (FEATURE_PATH, HISTORY_PATH):
            return charging(env, start)
        body = b'{"error":"Not found"}'
        start('404 Not Found', [('Content-Type', 'application/json'), ('Content-Length', str(len(body))), ('Cache-Control', 'no-store')])
        return [body]
    return app


def create_app(thermal_model, charging_model, token, manifest_path=None):
    t = thermal_app(thermal_model, token) if manifest_path is None else thermal_app(thermal_model, token, manifest_path)
    return dispatch(t, charging_app(charging_model, token))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('thermal_model')
    p.add_argument('charging_model')
    p.add_argument('--port', type=int, default=8767)
    args = p.parse_args()
    app = create_app(args.thermal_model, args.charging_model, os.environ.get('HEALTHCAR_RESEARCH_TOKEN', ''))
    with make_server('127.0.0.1', args.port, app) as server:
        server.serve_forever()


if __name__ == '__main__':
    main()
