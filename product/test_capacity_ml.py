import unittest
from capacity_ml import load, model_report, predict, CONTEXT, fit, forecast

class CapacityTests(unittest.TestCase):
    def test_fixed_cell_holdout(self):
        r=model_report()
        self.assertEqual(r["train_cells"],["B0005","B0006","B0007"])
        self.assertEqual(r["test_cell"],"B0018")
        self.assertEqual(r["test_windows"],122)
        self.assertGreater(r["training_windows"],0)
        self.assertGreaterEqual(r["mae_ah"],0)
        self.assertFalse(r["independent_ev_validation"])
    def test_actual_fit(self):
        m,r=load()
        last,delta=[(a+b)/2 for a,b in r["training_feature_ranges"]]
        h=[last-delta]*5+[last]
        out=predict({"context":CONTEXT,"capacity_ah":h})
        self.assertTrue(out["trained_model_inference"])
        self.assertAlmostEqual(out["estimate_ah"],forecast(m,last,delta))
        self.assertIsNone(out["confidence_interval"])
    def test_abstain(self):
        self.assertEqual(predict({"context":CONTEXT,"capacity_ah":[4.0]*6})["status"],"unavailable")
    def test_context_and_inputs(self):
        for p in ({"context":"EV","capacity_ah":[1]*6},{"context":CONTEXT,"capacity_ah":[1]*5},{"context":CONTEXT,"capacity_ah":[True]*6}):
            with self.assertRaises(ValueError): predict(p)
