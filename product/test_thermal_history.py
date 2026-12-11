import unittest, os
from copy import deepcopy
from datetime import datetime, timedelta
from thermal_history import features, predict_history, SIGNALS
from numeric_runtime import load, thermal

S = {'CUP2_00002':['2022-11-21T12:17:45.646000','2022-11-21T12:17:50','2022-11-21T12:27:40']}

def fixture():
    rows=[]
    for i in range(4):
        t=(datetime(2022,11,21,12,18)+timedelta(seconds=i*10)).isoformat()
        r=dict(asset_id='CUP2',session_id='CUP2_00002',time=t)
        for k,v in dict(temp=20+i,stator=30,speed=50,ambient=15,aux=0).items():
            r.update({k:v,k+'_age_s':0,k+'_source_time':t})
        rows.append(r)
    return rows

class ThermalHistoryTests(unittest.TestCase):
    def test_features(self):
        x=features(fixture(),S); self.assertEqual(x['slope'],.1);self.assertEqual(x['air_delta'],8);self.assertEqual(x['motor_delta'],7)
    def test_warmup(self):
        with self.assertRaises(ValueError):features(fixture()[:3],S)
    def test_gap(self):
        r=fixture();r.pop(1);r.append(deepcopy(r[-1]))
        with self.assertRaises(ValueError):features(r,S)
    def test_wrong_asset(self):
        r=fixture();r[0]['asset_id']='CUP3'
        with self.assertRaises(ValueError):features(r,S)
    def test_unknown_segment(self):
        r=fixture();r[0]['session_id']='CUP2_99999'
        with self.assertRaises(ValueError):features(r,S)
    def test_stale(self):
        r=fixture();r[-1]['speed_age_s']=4
        with self.assertRaises(ValueError):features(r,S)
    def test_future(self):
        r=fixture();r[-1]['temp_source_time']='2022-11-21T12:18:31'
        with self.assertRaises(ValueError):features(r,S)
    def test_nonfinite(self):
        r=fixture();r[-1]['aux']=float('nan')
        with self.assertRaises(ValueError):features(r,S)
    def test_history_provenance(self):
        r=fixture();r[0]['temp_source_time']='2022-11-21T12:17:40'
        with self.assertRaises(ValueError):features(r,S)
    @unittest.skipUnless(os.getenv('HEALTHCAR_THERMAL_TEST_MODEL'),'Private model not supplied')
    def test_original_model(self):
        b=load('thermal',os.environ['HEALTHCAR_THERMAL_TEST_MODEL']); r=fixture();p=predict_history(b,r,S)
        self.assertEqual(p['estimate_c'],thermal(b,features(r,S))['estimate_c']);self.assertEqual(p['target_time'],'2022-11-21T12:20:30');self.assertIsNone(p['fault_probability']);self.assertFalse(p['archived_parity_verified'])

if __name__=='__main__':unittest.main()
