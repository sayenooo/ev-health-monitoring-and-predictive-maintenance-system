import unittest,io,json
from original_thermal import metadata
from app import application
class ThermalTests(unittest.TestCase):
    def test_evidence(self):
        m=metadata()
        self.assertEqual(m["archive_predictions"],169208)
        self.assertEqual([r["rows"] for r in m["horizons"]],[51709,46704,40227,30568])
        self.assertEqual(m["horizons"][-1]["reported_improvement_pct"],34.1)
        self.assertAlmostEqual(m["horizons"][-1]["pooled_empirical_coverage"],.9187712640669982)
        self.assertFalse(m["original_inference_available"])
        self.assertFalse(m["trained_model_inference"])
    def test_inference_disabled(self):
        status=[]
        body=b"".join(application({"PATH_INFO":"/api/ml/thermal","REQUEST_METHOD":"POST","wsgi.input":io.BytesIO(b"{}"),"CONTENT_LENGTH":"2","CONTENT_TYPE":"application/json"},lambda s,h:status.append(s)))
        self.assertEqual(status,["503 Service Unavailable"])
        self.assertIn("not provisioned",json.loads(body)["error"])
