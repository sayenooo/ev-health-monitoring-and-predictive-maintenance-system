"""Loopback integration of both SHA-pinned models on one server.
Synthetic request history and a minimal test segment manifest; not field validation.
"""
import json
import os
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from wsgiref.simple_server import make_server
from private_workspace import create_app, THERMAL_PATH, HISTORY_PATH, FEATURE_PATH
from private_thermal_api import PACKAGE
from test_thermal_history import fixture, S
from numeric_runtime import load
from thermal_history import predict_history as thermal_predict
from charging_history import predict_history as charging_predict, features


@unittest.skipUnless(os.getenv('HEALTHCAR_THERMAL_TEST_MODEL') and os.getenv('HEALTHCAR_CHARGING_TEST_MODEL'), 'Both private exports required')
class WorkspaceModels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        manifest = Path(cls.tmp.name) / 'manifest.json'
        manifest.write_text(json.dumps(dict(package_sha256=PACKAGE, session_fields=['source_start','first_snapshot','last_snapshot'], sessions=S)))
        t, c = (os.environ[k] for k in ('HEALTHCAR_THERMAL_TEST_MODEL','HEALTHCAR_CHARGING_TEST_MODEL'))
        cls.t, cls.c = load('thermal', t), load('charging', c)
        cls.token = 'workspace-test-only-' + 'x'*32
        cls.server = make_server('127.0.0.1', 0, create_app(t, c, cls.token, manifest))
        cls.addClassCleanup(cls.server.server_close)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.addClassCleanup(cls.thread.join)
        cls.addClassCleanup(cls.server.shutdown)
        cls.url = f'http://127.0.0.1:{cls.server.server_port}'

    def request(self, path, payload=None, auth=True):
        headers = {'Content-Type':'application/json'}
        if auth: headers['Authorization'] = 'Bearer '+self.token
        request = Request(self.url+path, data=None if payload is None else json.dumps(payload).encode(), headers=headers)
        try:
            with urlopen(request, timeout=5) as response:
                return response.status, response.read()
        except HTTPError as exc:
            return exc.code, exc.read()

    def charging_payload(self):
        start = dict(row_id=100, start='2021-08-01T12:00:00', **{k:next(iter(m)) for k,m in zip(self.c['categorical'],self.c['category_maps'])})
        return dict(start=start, completions=[], complete_through=start['start'])

    def test_home(self):
        code, body = self.request('/')
        self.assertEqual(code, 200)
        self.assertIn(b'href="/thermal"', body)
        self.assertIn(b'href="/charging"', body)

    def test_thermal_prediction(self):
        rows = fixture()
        code, body = self.request(THERMAL_PATH, {'snapshots':rows})
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body), thermal_predict(self.t,rows,S))
        self.assertFalse(json.loads(body)['field_validated'])

    def test_charging_prediction(self):
        p = self.charging_payload()
        code, body = self.request(HISTORY_PATH, p)
        self.assertEqual(code, 200)
        d = json.loads(body)
        self.assertEqual(d['technical_termination_probability'], charging_predict(self.c,**p)['technical_termination_probability'])
        self.assertIsNone(d['physical_failure_probability'])

    def test_charging_direct(self):
        p = self.charging_payload()
        a = self.request(HISTORY_PATH, p)
        b = self.request(FEATURE_PATH, {'features':features(self.c,**p)})
        self.assertEqual((a[0],b[0]),(200,200))
        self.assertEqual(json.loads(a[1])['technical_termination_probability'],json.loads(b[1])['technical_termination_probability'])

    def test_auth_both(self):
        self.assertEqual(self.request(THERMAL_PATH, {'snapshots':fixture()},False)[0],401)
        self.assertEqual(self.request(HISTORY_PATH,self.charging_payload(),False)[0],401)

    def test_isolation_after_bad_input(self):
        p = self.charging_payload()
        before = self.request(HISTORY_PATH,p)
        self.assertEqual(self.request(THERMAL_PATH,{'snapshots':[]})[0],400)
        self.assertEqual(before,self.request(HISTORY_PATH,p))
        before = self.request(THERMAL_PATH,{'snapshots':fixture()})
        self.assertEqual(self.request(HISTORY_PATH,{})[0],400)
        self.assertEqual(before,self.request(THERMAL_PATH,{'snapshots':fixture()}))

    def test_unknown(self):
        self.assertEqual(self.request('/api/research/unknown')[0],404)

    def test_charging_page(self):
        code, body = self.request('/charging')
        self.assertEqual(code,200)
        self.assertIn(b'Charging Analytics',body)

if __name__=='__main__': unittest.main()
