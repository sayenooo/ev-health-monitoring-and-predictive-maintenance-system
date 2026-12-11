"""Loopback-only CUP2 +120 s research API; not mounted on public app."""
import argparse
import hmac
import json
import os
from pathlib import Path
from wsgiref.simple_server import make_server
from numeric_runtime import load, thermal
from thermal_history import predict_history, SIGNALS

PATH = '/api/research/thermal/history'
MAX_BYTES = 32768
PACKAGE = '6da89f202900fcab9d2d624ae4fcb34155a7d3c1ea70ad189a22c1a0d254e8b4'
MANIFEST = Path(__file__).resolve().parents[1] / 'components/thermal/reference/runtime_sources.json'


def create_app(model_path, token, manifest_path=MANIFEST):
    if not isinstance(token, str) or len(token) < 32 or not token.isascii():
        raise ValueError('Private ASCII token of at least 32 characters required')
    bundle = load('thermal', model_path)
    page = Path(__file__).with_name('private_thermal.html').read_bytes()
    manifest = json.loads(Path(manifest_path).read_text())
    if manifest['package_sha256'] != PACKAGE or manifest['session_fields'] != ['source_start', 'first_snapshot', 'last_snapshot']:
        raise ValueError('Unexpected research manifest')
    sessions = {k:v for k,v in manifest['sessions'].items() if k.startswith('CUP2_')}
    if not sessions:
        raise ValueError('No CUP2 sessions')

    def application(env, start):
        def reply(status, data):
            body = json.dumps(data, allow_nan=False).encode()
            start(status, [('Content-Type','application/json'),('Content-Length',str(len(body))),
                           ('Cache-Control','no-store'),('X-Content-Type-Options','nosniff')])
            return [body]
        if env.get('PATH_INFO') == '/' and env.get('REQUEST_METHOD') == 'GET':
            start('200 OK', [('Content-Type','text/html; charset=utf-8'),
                             ('Content-Length',str(len(page))),('Cache-Control','no-store'),
                             ('X-Content-Type-Options','nosniff'),('Referrer-Policy','no-referrer'),
                             ('Content-Security-Policy', "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; form-action 'none'; frame-ancestors 'none'; base-uri 'none'")])
            return [page]
        if env.get('PATH_INFO') != PATH:
            return reply('404 Not Found', {'error':'Not found'})
        auth = env.get('HTTP_AUTHORIZATION', '')
        if not auth.isascii() or not hmac.compare_digest(auth, 'Bearer '+token):
            return reply('401 Unauthorized', {'error':'Unauthorized'})
        if env.get('REQUEST_METHOD') != 'POST':
            return reply('405 Method Not Allowed', {'error':'POST required'})
        if env.get('CONTENT_TYPE','').split(';')[0] != 'application/json':
            return reply('415 Unsupported Media Type', {'error':'JSON required'})
        try:
            n = int(env.get('CONTENT_LENGTH','0'))
        except ValueError:
            n = 0
        if not 0 < n <= MAX_BYTES:
            return reply('413 Payload Too Large', {'error':'Invalid body size'})
        try:
            raw = env['wsgi.input'].read(n)
            if len(raw) != n:
                raise ValueError('Incomplete body')
            data = json.loads(raw)
            if not isinstance(data,dict) or set(data) != {'snapshots'}:
                raise ValueError('Expected snapshots')
            rows = data['snapshots']
            if not isinstance(rows,list) or len(rows) != 4:
                raise ValueError('Four snapshots required')
            base = {'asset_id','session_id','time'}
            allowed = base | {k+s for k in SIGNALS for s in ('','_age_s','_source_time')}
            for row in rows:
                if not isinstance(row,dict) or not base <= set(row) <= allowed:
                    raise ValueError('Unexpected snapshot fields')
            result = predict_history(bundle, rows, sessions)
        except (ValueError, TypeError, KeyError, OverflowError, RecursionError):
            return reply('400 Bad Request', {'error':'Invalid historical snapshots'})
        return reply('200 OK',result)
    return application


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model')
    parser.add_argument('--port',type=int,default=8766)
    args = parser.parse_args()
    app = create_app(args.model, os.environ.get('HEALTHCAR_RESEARCH_TOKEN',''))
    with make_server('127.0.0.1',args.port,app) as server:
        server.serve_forever()

if __name__ == '__main__':
    main()
