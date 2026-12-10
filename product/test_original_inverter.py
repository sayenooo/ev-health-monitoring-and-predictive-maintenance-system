import unittest,os
from unittest.mock import patch
from original_inverter import metadata,issue,bundle,InverterUnavailable,predict
class InverterTests(unittest.TestCase):
    def tearDown(self):bundle.cache_clear()
    def test_archive_only(self):
        with patch.dict(os.environ,{},clear=True):
            bundle.cache_clear();m=metadata()
            self.assertFalse(m["original_ridge_available"])
            self.assertEqual(m["archived_metrics"]["A"]["n_test_total"],622)
            self.assertEqual(m["archived_metrics"]["B"]["n_test_total"],526)
            self.assertFalse(m["full_g6_acceptance"])
            with self.assertRaises(InverterUnavailable):issue({"origin_id":0})
    def test_invalid_input(self):
        with self.assertRaises(ValueError):issue({"origin_id":True})
    def test_wrong_hash(self):
        import tempfile
        with tempfile.NamedTemporaryFile() as f:
            f.write(b"{}");f.flush()
            with patch.dict(os.environ,{"HEALTHCAR_INVERTER_BUNDLE":f.name,"HEALTHCAR_INVERTER_BUNDLE_SHA256":"0"*64}):
                bundle.cache_clear()
                with self.assertRaises(InverterUnavailable):bundle()
    def test_formula(self):
        self.assertAlmostEqual(predict({"intercept":1,"weights":[2],"mean":[3],"scale":[4]},[5]),2)
