import unittest
from original_motor import metadata,issue
class MotorTests(unittest.TestCase):
    def test_parity_and_negative_result(self):
        m=metadata()
        self.assertEqual(m["test_windows"],836)
        self.assertTrue(m["archive_parity"])
        self.assertAlmostEqual(m["mae_log"],0.06433319891125931,places=7)
        self.assertAlmostEqual(m["persistence_mae_log"],0.048009331301349004,places=7)
        self.assertGreater(m["mae_log"],m["persistence_mae_log"])
        self.assertFalse(m["field_validated"])
    def test_issue(self):
        t=metadata()["origins"][0]
        d=issue({"origin_s":t})
        self.assertEqual(d["target_s"],t+300)
        self.assertTrue(d["trained_model_inference"])
        self.assertNotIn("true_log_rms",d)
    def test_reject(self):
        for v in (-1,True,"100"):
            with self.assertRaises(ValueError):issue({"origin_s":v})
