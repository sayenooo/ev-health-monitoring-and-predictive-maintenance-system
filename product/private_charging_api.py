"""Loopback-only Charging B research API; not mounted on the public app."""
import argparse
import hmac
import json
import os
from pathlib import Path
from wsgiref.simple_server import make_server
from numeric_runtime import load, charging
from charging_history import predict_history

FEATURE_PATH = "/api/research/charging-b"
HISTORY_PATH = FEATURE_PATH + "/history"
MAX_HISTORY_ROWS = 5000
MAX_HISTORY_BYTES = 2_000_000


def create_app(model_path, token):
    if not isinstance(token, str) or len(token) < 32 or not token.isascii():
        raise ValueError('A private ASCII token of at least 32 characters is required')
    bundle = load('charging', model_path)
    page = Path(__file__).with_name('private_charging.html').read_bytes()

    def application(env, start):
        def reply(status, data):
            body = json.dumps(data, allow_nan=False).encode()
            start(status, [('Content-Type', 'application/json'),
                           ('Content-Length', str(len(body))),
                           ('Cache-Control', 'no-store')])
            return [body]

        path = env.get('PATH_INFO')
        if path == '/' and env.get('REQUEST_METHOD') == 'GET':
            start('200 OK', [('Content-Type', 'text/html; charset=utf-8'),
                             ('Content-Length', str(len(page))), ('Cache-Control', 'no-store'),
                             ('X-Content-Type-Options', 'nosniff'), ('Referrer-Policy', 'no-referrer'),
                             ('Content-Security-Policy', "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; form-action 'none'; frame-ancestors 'none'; base-uri 'none'")])
            return [page]
        if path not in (FEATURE_PATH, HISTORY_PATH):
            return reply('404 Not Found', {'error': 'Not found'})
        auth = env.get('HTTP_AUTHORIZATION', '')
        if not auth.isascii() or not hmac.compare_digest(auth, 'Bearer ' + token):
            return reply('401 Unauthorized', {'error': 'Unauthorized'})
        if env.get('REQUEST_METHOD') != 'POST':
            return reply('405 Method Not Allowed', {'error': 'POST required'})
        if env.get('CONTENT_TYPE', '').split(';')[0] != 'application/json':
            return reply('415 Unsupported Media Type', {'error': 'JSON required'})
        try:
            n = int(env.get('CONTENT_LENGTH', '0'))
        except ValueError:
            n = 0
        if not 0 < n <= (MAX_HISTORY_BYTES if path == HISTORY_PATH else 8192):
            return reply('413 Payload Too Large', {'error': 'Invalid body size'})
        try:
            raw = env['wsgi.input'].read(n)
            if len(raw) != n:
                raise ValueError('Incomplete body')
            payload = json.loads(raw)
            if path == HISTORY_PATH:
                if not isinstance(payload, dict) or set(payload) != {'start', 'completions', 'complete_through'}:
                    raise ValueError('Expected historical session and completions')
                origin, records = payload['start'], payload['completions']
                if not isinstance(origin, dict) or set(origin) != {'row_id', 'start', *bundle['categorical']}:
                    raise ValueError('Invalid origin fields')
                if not isinstance(records, list) or len(records) > MAX_HISTORY_ROWS:
                    raise ValueError('Invalid completion inventory')
                for record in records:
                    if not isinstance(record, dict) or set(record) != {'row_id', 'start', 'end', 'reported_at', 'technical', 'Charging Post ID'} or type(record['Charging Post ID']) is not str:
                        raise ValueError('Invalid completion fields')
                result = predict_history(bundle, origin, records, payload['complete_through'])
            else:
                if not isinstance(payload, dict) or set(payload) != {'features'} or not isinstance(payload['features'], dict):
                    raise ValueError('Expected prepared features')
                result = charging(bundle, payload['features'])
        except (ValueError, TypeError, KeyError, OverflowError, RecursionError):
            return reply('400 Bad Request', {'error': 'Invalid historical research input'})
        result.update(trained_model_inference=True, historical_research_only=True,
                      causal_history_verified=False, horizon_minutes=30)
        return reply('200 OK', result)
    return application


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model')
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    app = create_app(args.model, os.environ.get('HEALTHCAR_RESEARCH_TOKEN', ''))
    with make_server('127.0.0.1', args.port, app) as server:
        server.serve_forever()


if __name__ == '__main__':
    main()
