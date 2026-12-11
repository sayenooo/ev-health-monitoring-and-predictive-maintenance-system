"""Socket-level HTTP integration tests with an optional private pinned model."""
import json
import http.client
import os
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from wsgiref.simple_server import make_server
from private_charging_api import create_app, HISTORY_PATH, FEATURE_PATH
from numeric_runtime import load
from charging_history import features


@unittest.skipUnless(os.getenv('HEALTHCAR_CHARGING_TEST_MODEL'), 'Private pinned model not supplied')
class HistoryHTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = os.environ['HEALTHCAR_CHARGING_TEST_MODEL']
        cls.bundle = load('charging', path)
        cls.token = 'test-only-token-' + 'x' * 32
        cls.server = make_server('127.0.0.1', 0, create_app(path, cls.token))
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f'http://127.0.0.1:{cls.server.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join()
        cls.server.server_close()

    def payload(self):
        s = dict(row_id=100, start='2021-08-01T12:00:00', **{k:next(iter(m)) for k,m in zip(self.bundle['categorical'],self.bundle['category_maps'])})
        r = dict(row_id=1,start='2021-08-01T10:00:00',end='2021-08-01T10:20:00',reported_at='2021-08-01T11:00:00',technical=True,**{'Charging Post ID':s['Charging Post ID']})
        return dict(start=s,completions=[r],complete_through=s['start'])

    def request(self, payload, path=HISTORY_PATH, authorized=True):
        headers={'Content-Type':'application/json'}
        if authorized: headers['Authorization']='Bearer '+self.token
        req=Request(self.base+path,data=json.dumps(payload).encode(),headers=headers,method='POST')
        try:
            with urlopen(req,timeout=5) as resp: return resp.status,json.load(resp)
        except HTTPError as e:
            return e.code,json.load(e)

    def test_success_and_feature_parity(self):
        p=self.payload(); code,result=self.request(p)
        self.assertEqual(code,200)
        code,direct=self.request({'features':features(self.bundle,p['start'],p['completions'],p['complete_through'])},FEATURE_PATH)
        self.assertEqual(code,200)
        self.assertEqual(result['technical_termination_probability'],direct['technical_termination_probability'])
        self.assertTrue(result['trained_model_inference'])
        self.assertFalse(result['causal_history_verified'])
        self.assertIsNone(result['physical_failure_probability'])

    def test_future_reports_excluded(self):
        p=self.payload();p['completions'][0]['reported_at']=p['start']['start']
        a=self.request(p);p['completions']=[];b=self.request(p)
        self.assertEqual(a[0],200);self.assertEqual(a,b)

    def test_missing_watermark(self):
        p=self.payload();del p['complete_through'];self.assertEqual(self.request(p)[0],400)

    def test_incomplete_history(self):
        p=self.payload();p['complete_through']='2021-08-01T11:59:00';self.assertEqual(self.request(p)[0],400)

    def test_duplicate(self):
        p=self.payload();p['completions']*=2;self.assertEqual(self.request(p)[0],400)

    def test_extra_fields(self):
        p=self.payload();p['start']['target']=1;self.assertEqual(self.request(p)[0],400)

    def test_missing_completion_field(self):
        p=self.payload();del p['completions'][0]['technical'];self.assertEqual(self.request(p)[0],400)

    def test_unauthorized(self):
        self.assertEqual(self.request(self.payload(),authorized=False)[0],401)

    def test_too_many_records(self):
        p=self.payload();p['completions']*=5001;self.assertEqual(self.request(p)[0],400)

    def test_body_limit(self):
        conn=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=5)
        try:
            conn.putrequest('POST',HISTORY_PATH)
            conn.putheader('Authorization','Bearer '+self.token)
            conn.putheader('Content-Type','application/json')
            conn.putheader('Content-Length','2000001')
            conn.endheaders()
            self.assertEqual(conn.getresponse().status,413)
        finally:
            conn.close()

if __name__=='__main__': unittest.main()
