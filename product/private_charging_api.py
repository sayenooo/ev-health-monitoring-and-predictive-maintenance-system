"""Loopback-only Charging B research API; not mounted on the public app."""
import argparse
import hmac
import json
import os
from wsgiref.simple_server import make_server
from numeric_runtime import load, charging


def create_app(model_path, token):
    if not isinstance(token, str) or len(token) < 32 or not token.isascii():
        raise ValueError('A private ASCII token of at least 32 characters is required')
    bundle = load('charging', model_path)

    def application(env, start):
        def reply(status, data):
            body = json.dumps(data, allow_nan=False).encode()
            start(status, [('Content-Type', 'application/json'),
                           ('Content-Length', str(len(body))),
                           ('Cache-Control', 'no-store')])
            return [body]

        if env.get('PATH_INFO') != '/api/research/charging-b':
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
        if not 0 < n <= 8192:
            return reply('413 Payload Too Large', {'error': 'Invalid body size'})
        try:
            payload = json.loads(env['wsgi.input'].read(n))
            if not isinstance(payload, dict) or set(payload) != {'features'} or not isinstance(payload['features'], dict):
                raise ValueError('Expected prepared features')
            result = charging(bundle, payload['features'])
        except (ValueError, TypeError, OverflowError):
            return reply('400 Bad Request', {'error': 'Invalid prepared research features'})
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
