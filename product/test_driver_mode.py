import io
import json
import unittest
from app import application

def request(path, data=None):
    statuses=[]
    b=json.dumps(data).encode() if data is not None else b""
    content=b"".join(application({"PATH_INFO":path,"REQUEST_METHOD":"POST" if data is not None else "GET","CONTENT_TYPE":"application/json","CONTENT_LENGTH":str(len(b)),"wsgi.input":io.BytesIO(b)},lambda s,h:statuses.append((s,dict(h)))))
    return statuses[0],content

class DriverModeTests(unittest.TestCase):
    def test_routes(self):
        for path,mime in [("/driver","text/html"),("/driver.css","text/css"),("/studio.css","text/css"),("/driver.js","application/javascript"),("/driver-vehicle.webp","image/webp")]:
            (status,headers),body=request(path)
            self.assertEqual(status,"200 OK")
            self.assertTrue(headers["Content-Type"].startswith(mime))
            self.assertEqual(headers["Cache-Control"],"no-store")
            self.assertTrue(body)
    def test_empty_entry(self):
        _,body=request("/driver")
        self.assertIn(b"No measurements",body)
        self.assertIn(b'href="/studio.css"',body)
        _,cockpit=request("/cockpit")
        self.assertIn(b'href="/studio.css"',cockpit)
        self.assertIn(b'data-theme="light"',cockpit)
        self.assertIn(b"not a fault diagnosis",body)
    def test_data_contract(self):
        _,body=request("/api/analyze",{"csv":"t_s,coolant_temp_c\\n0,35\\n10,42\\n20,".replace("\\n","\n"),"thresholds":{"coolant_temp_c":{"max":40}}})
        result=json.loads(body)
        self.assertEqual(result["channels"]["coolant_temp_c"]["breach_count"],1)
        self.assertIsNone(result["channels"]["coolant_temp_c"]["latest"])
        self.assertFalse(result["field_validated"])
        self.assertFalse(result["trained_model_inference"])
