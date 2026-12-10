import unittest
from original_soh import metadata,issue
class OriginalTests(unittest.TestCase):
    def test_parity(self):
        m=metadata()
        self.assertEqual(m["fit_cells"],["B0007","B0018"])
        self.assertEqual(m["heldout_cell"],"B0005")
        self.assertEqual(m["calibration_cell"],"B0006")
        self.assertEqual([f["test_windows"] for f in m["folds"]],[158,153])
        self.assertTrue(all(f["archive_parity"] for f in m["folds"]))
        self.assertAlmostEqual(m["folds"][0]["mae_pp"],0.8690889708961914,places=7)
        self.assertAlmostEqual(m["folds"][1]["mae_pp"],1.1449240950704143,places=7)
    def test_forecast(self):
        for h in (5,10):
            d=issue({"horizon_cycles":h,"origin_cycle":80})
            self.assertEqual(d["target_cycle"],80+h)
            self.assertTrue(d["trained_model_inference"])
            self.assertNotIn("true_soh_pct",d)
            self.assertLess(d["lower_pct"],d["forecast_soh_pct"])
            self.assertLess(d["forecast_soh_pct"],d["upper_pct"])
    def test_bad_input(self):
        for p in ({"horizon_cycles":1,"origin_cycle":80},{"horizon_cycles":5,"origin_cycle":5},{"horizon_cycles":10,"origin_cycle":168},{"horizon_cycles":5,"origin_cycle":True}):
            with self.assertRaises(ValueError):issue(p)
