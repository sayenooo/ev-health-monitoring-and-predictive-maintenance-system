import io
import json
import unittest
from app import analyze, application

class ProductTests(unittest.TestCase):
    def test_real_calculation(self):
        x=analyze({"csv":"t_s,battery_v\n0,370\n10,380\n20,\n30,390","thresholds":{"battery_v":{"max":375}}})
        c=x["channels"]["battery_v"]
        self.assertEqual(x["rows"],4)
        self.assertEqual(c["mean"],380)
        self.assertEqual(c["breach_count"],2)
        self.assertEqual(c["missing"],1)
        self.assertEqual(c["state"],"review")
        self.assertFalse(x["trained_model_inference"])
    def test_missing_latest(self):
        c=analyze({"csv":"t_s,coolant_temp_c\n0,35\n10,"})["channels"]["coolant_temp_c"]
        self.assertEqual(c["state"],"unavailable")
        self.assertIsNone(c["latest"])
    def test_trend(self):
        text="t_s,coolant_temp_c\n"+"\n".join(f"{i*10},{20+i}" for i in range(8))
        c=analyze({"csv":text})["channels"]["coolant_temp_c"]
        self.assertAlmostEqual(c["trend"]["estimate"],39)
        self.assertEqual(c["state"],"not_configured")
    def test_invalid_csv(self):
        for raw in ("t_s,battery_v\n1,10\n1,20","t_s,battery_v\n0,nan","t_s,unknown\n0,1","t_s,battery_v\n0,1,2"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                analyze({"csv":raw})
    def test_http(self):
        body=json.dumps({"csv":"t_s,battery_v\n0,370"}).encode()
        status=[]
        result=b"".join(application({"REQUEST_METHOD":"POST","PATH_INFO":"/api/analyze","CONTENT_TYPE":"application/json","CONTENT_LENGTH":str(len(body)),"wsgi.input":io.BytesIO(body)},lambda s,h:status.append(s)))
        self.assertEqual(status,["200 OK"])
        self.assertEqual(json.loads(result)["rows"],1)
    def test_home(self):
        status=[]
        result=b"".join(application({"REQUEST_METHOD":"GET","PATH_INFO":"/"},lambda s,h:status.append(s)))
        self.assertEqual(status,["200 OK"])
        self.assertIn(b"Analyze telemetry",result)

if __name__=="__main__":
    unittest.main()
