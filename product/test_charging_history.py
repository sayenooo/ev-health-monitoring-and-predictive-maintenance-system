import unittest
from charging_history import features, predict_history
from numeric_runtime import load
import os

B = {'categorical':['Charging Post ID','Location Information','District Name'],
     'category_maps':[{'p':0},{'l':0},{'d':0}]}
S = {'row_id':100,'start':'2021-08-01T12:00:00','Charging Post ID':'p','Location Information':'l','District Name':'d'}
T = S['start']
R = {'row_id':1,'start':'2021-08-01T10:00:00','end':'2021-08-01T10:20:00','reported_at':'2021-08-01T11:00:00','technical':True,'Charging Post ID':'p'}

class HistoryTests(unittest.TestCase):
    def f(self, records=(), **kw):
        return features(B, S, records, kw.get('watermark',T))
    def test_empty(self):
        x=self.f(); self.assertEqual(x['technical_rate_7d'],.1); self.assertEqual(x['has_history'],0)
    def test_valid(self):
        x=self.f([R]); self.assertAlmostEqual(x['target30_rate_7d'],2/11); self.assertEqual(x['previous_session_technical'],1)
    def test_future_report(self):
        self.assertEqual(self.f([dict(R,reported_at='2021-08-01T12:01:00')]),self.f())
    def test_equal_report(self):
        self.assertEqual(self.f([dict(R,reported_at=T)]),self.f())
    def test_other_post(self):
        self.assertEqual(self.f([dict(R,**{'Charging Post ID':'other'})]),self.f())
    def test_window_boundary(self):
        x=self.f([dict(R,start='2021-07-25T11:40:00',end='2021-07-25T12:00:00')]); self.assertAlmostEqual(x['target30_rate_7d'],2/11)
    def test_incomplete(self):
        with self.assertRaises(ValueError): self.f(watermark='2021-08-01T11:59:00')
    def test_duplicate(self):
        with self.assertRaises(ValueError): self.f([R,R])
    def test_invalid_clock(self):
        with self.assertRaises(ValueError): self.f([dict(R,reported_at='2021-08-01T09:00:00')])
    def test_original_model(self):
        path=os.getenv('HEALTHCAR_CHARGING_TEST_MODEL')
        if not path: self.skipTest('Private pinned model not supplied')
        b=load('charging',path); s=dict(S,**{k:next(iter(m)) for k,m in zip(b['categorical'],b['category_maps'])})
        result=predict_history(b,s,[],T)
        self.assertTrue(0<=result['technical_termination_probability']<=1)
        self.assertIsNone(result['physical_failure_probability'])
        self.assertFalse(result['causal_history_verified'])

if __name__=='__main__': unittest.main()
