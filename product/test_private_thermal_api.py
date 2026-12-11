"""Actual loopback HTTP tests; require private original export."""
import json
import os
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from wsgiref.simple_server import make_server
from private_thermal_api import create_app, PATH, PACKAGE
from test_thermal_history import fixture, S
from thermal_history import predict_history
from numeric_runtime import load

@unittest.skipUnless(os.getenv('HEALTHCAR_THERMAL_TEST_MODEL'),'Private model not supplied')
class ThermalHTTP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.addClassCleanup(cls.tmp.cleanup)
        p=Path(cls.tmp.name)/'manifest.json'
        p.write_text(json.dumps(dict(package_sha256=PACKAGE,session_fields=['source_start','first_snapshot','last_snapshot'],sessions=S)))
        cls.model=os.environ['HEALTHCAR_THERMAL_TEST_MODEL'];cls.token='x'*32
        cls.server=make_server('127.0.0.1',0,create_app(cls.model,cls.token,p))
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.base=f'http://127.0.0.1:{cls.server.server_port}'
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.thread.join();cls.server.server_close()
    def req(self,rows=None,token=None,path=PATH,method='POST',ctype='application/json',raw=None):
        data=json.dumps({'snapshots':fixture() if rows is None else rows}).encode() if raw is None else raw
        req=Request(self.base+path,data=data,method=method,headers={'Content-Type':ctype,'Authorization':'Bearer '+(self.token if token is None else token)})
        try:
            with urlopen(req,timeout=5) as response:return response.status,json.load(response)
        except HTTPError as e:return e.code,json.load(e)
    def test_original(self):
        code,d=self.req();self.assertEqual(code,200)
        self.assertEqual(d,predict_history(load('thermal',self.model),fixture(),S))
        self.assertFalse(d['archived_parity_verified']);self.assertIsNone(d['fault_probability'])
    def test_auth(self):self.assertEqual(self.req(token='bad')[0],401)
    def test_method(self):self.assertEqual(self.req(method='GET')[0],405)
    def test_route(self):self.assertEqual(self.req(path='/missing')[0],404)
    def test_media(self):self.assertEqual(self.req(ctype='text/plain')[0],415)
    def test_json(self):self.assertEqual(self.req(raw=b'{')[0],400)
    def test_size(self):self.assertEqual(self.req(raw=b'x'*32769)[0],413)
    def test_warmup(self):self.assertEqual(self.req(fixture()[:3])[0],400)
    def test_stale(self):
        r=fixture();r[-1]['speed_age_s']=4;self.assertEqual(self.req(r)[0],400)
    def test_future(self):
        r=fixture();r[-1]['temp_source_time']='2022-11-21T12:18:31';self.assertEqual(self.req(r)[0],400)
    def test_extra(self):
        r=fixture();r[-1]['target']=1;self.assertEqual(self.req(r)[0],400)
    def test_segment(self):
        r=fixture();r[-1]['session_id']='CUP2_99999';self.assertEqual(self.req(r)[0],400)
if __name__=='__main__':unittest.main()
