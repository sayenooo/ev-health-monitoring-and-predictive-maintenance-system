import json,unittest
from unittest.mock import patch
from model_center import catalog
from app import application
class CatalogTests(unittest.TestCase):
    def test_live_registry(self):
        with patch.dict("os.environ",{},clear=True):
            m=catalog()
        self.assertEqual(m["component_count"],5)
        self.assertEqual(m["counts"],{"historical_inference":2,"archive_only":3,"unavailable":0})
        self.assertFalse(m["field_validated"])
        self.assertEqual([x["id"] for x in m["components"]],["battery","motor","inverter","thermal","charging"])
        self.assertEqual(m["components"][0]["evidence_count"],311)
        self.assertEqual(m["components"][1]["evidence_count"],836)
        self.assertTrue(all(not x["field_validated"] for x in m["components"]))
    def test_fail_closed(self):
        from original_soh import OriginalUnavailable
        def fail():raise OriginalUnavailable("private error")
        m=catalog({k:fail for k in ("battery","motor","inverter","thermal","charging")})
        self.assertEqual(m["counts"]["unavailable"],5)
        self.assertTrue(all(x["evidence_count"] is None and not x["metrics"] and x["reference_sha256"] is None for x in m["components"]))
        self.assertNotIn("private error",json.dumps(m))
    def test_bad_metadata(self):
        m=catalog({k:lambda:{"field_validated":True} for k in ("battery","motor","inverter","thermal","charging")})
        self.assertEqual(m["counts"]["unavailable"],5)
    def test_recorded_local_verification(self):
        with patch.dict("os.environ",{},clear=True):
            m={x["id"]:x for x in catalog()["components"]}
        for k,n in (("thermal",7629),("charging",155841)):
            self.assertEqual(m[k]["status"],"archive_only")
            p=m[k]["local_verification"]
            self.assertEqual(p["rows"],n)
            self.assertFalse(p["server_inference_verified"])
            self.assertFalse(p["field_validated"])
            self.assertLessEqual(p["max_abs_delta"],1e-9)
    def test_api(self):
        status=[]
        b=b"".join(application({"PATH_INFO":"/api/models","REQUEST_METHOD":"GET"},lambda s,h:status.append(s)))
        self.assertEqual(status,["200 OK"])
        self.assertEqual(json.loads(b)["product_version"],"3.9.0")
