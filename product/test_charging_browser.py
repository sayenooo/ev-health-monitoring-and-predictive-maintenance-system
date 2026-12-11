"""Local browser smoke test; requires the private SHA-pinned model."""
import json
import os
import threading
from wsgiref.simple_server import make_server
from private_charging_api import create_app
from numeric_runtime import load
from charging_history import predict_history

def main():
    from playwright.sync_api import sync_playwright, expect
    model = os.environ['HEALTHCAR_CHARGING_TEST_MODEL']
    bundle = load('charging', model)
    token = 'browser-test-only-' + 'x' * 32
    start = dict(row_id=100, start='2021-08-01T12:00:00', **{
        k: next(iter(m)) for k, m in zip(bundle['categorical'], bundle['category_maps'])})
    record = dict(row_id=1, start='2021-08-01T10:00:00', end='2021-08-01T10:20:00',
                  reported_at='2021-08-01T11:00:00', technical=True,
                  **{'Charging Post ID': start['Charging Post ID']})
    payload = dict(start=start, completions=[record], complete_through=start['start'])
    expected = predict_history(bundle, **payload)
    server = make_server('127.0.0.1', 0, create_app(model, token))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    passed = []
    try:
        with sync_playwright() as p:
            options = dict(headless=True, args=['--disable-dev-shm-usage'])
            if os.getenv('CHROMIUM_PATH'):
                options['executable_path'] = os.environ['CHROMIUM_PATH']
            browser = p.chromium.launch(**options)
            page = browser.new_page(viewport={'width': 1280, 'height': 900})
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.goto(f'http://127.0.0.1:{server.server_port}/')
            expect(page.locator('#prob')).to_have_text('—')
            expect(page.locator('#bar')).to_be_hidden()
            passed.append('empty initial result')
            page.locator('#token').fill(token)
            page.locator('#payload').fill(json.dumps(payload))
            page.locator('#run').click()
            expect(page.locator('#status')).to_have_text('Original model inference completed.')
            expect(page.locator('#prob')).to_have_text(f"{expected['technical_termination_probability']*100:.2f}%")
            expect(page.locator('#review')).to_have_text('Review flagged' if expected['review'] else 'No review flag')
            expect(page.locator('#horizon')).to_have_text('30 min')
            expect(page.locator('#history')).to_have_text('Caller asserted')
            passed.append('original model result and metadata')
            page.locator('#token').fill('z'*32)
            page.locator('#run').click()
            expect(page.locator('#status')).to_have_text('Request rejected (HTTP 401).')
            expect(page.locator('#prob')).to_have_text('—')
            expect(page.locator('#bar')).to_be_hidden()
            passed.append('unauthorized clears stale output')
            page.locator('#token').fill(token)
            page.locator('#payload').fill('{bad json}')
            page.locator('#run').click()
            expect(page.locator('#run')).to_be_enabled()
            expect(page.locator('#prob')).to_have_text('—')
            passed.append('malformed JSON')
            page.locator('#file').set_input_files({'name':'request.json','mimeType':'application/json','buffer':json.dumps(payload).encode()})
            expect(page.locator('#status')).to_have_text('Request imported; ready for validation.')
            page.locator('#run').click()
            expect(page.locator('#status')).to_have_text('Original model inference completed.')
            passed.append('JSON upload and inference')
            page.set_viewport_size({'width':390,'height':844})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Mobile horizontal overflow'
            passed.append('mobile no horizontal overflow')
            assert not errors, errors
            passed.append('no uncaught page errors')
            browser.close()
    finally:
        server.shutdown()
        thread.join()
        server.server_close()
    print(json.dumps({'passed':len(passed),'checks':passed,'field_validated':False,'public_deployment_verified':False},indent=2))

if __name__=='__main__':
    main()
