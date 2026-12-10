import unittest,io,json
from original_charging import metadata
from app import application
class ChargingTests(unittest.TestCase):
    def test_source_separation(self):
        m=metadata()
        self.assertEqual(m["current"]["trials"],238)
        self.assertEqual(m["session"]["test_sessions"],155841)
        self.assertEqual(m["historical_replay"]["records"],560329)
        self.assertEqual(m["session"]["selected_model"],"HistGradientBoosting")
        self.assertFalse(m["current"]["usefulness_gate_passed"])
        self.assertFalse(m["original_inference_available"])
        self.assertIsNone(m["physical_failure_probability"])
        self.assertFalse(m["field_validated"])
    def test_api_read_only(self):
        for method,code in [("GET","200 OK"),("POST","503 Service Unavailable")]:
            status=[]
            raw=b"".join(application({"PATH_INFO":"/api/ml/charging","REQUEST_METHOD":method,"wsgi.input":io.BytesIO(b"{}"),"CONTENT_LENGTH":"2","CONTENT_TYPE":"application/json"},lambda s,h:status.append(s)))
            self.assertEqual(status,[code])
            d=json.loads(raw)
            if method=="GET":self.assertFalse(d["trained_model_inference"])
            else:self.assertIn("not provisioned",d["error"])
