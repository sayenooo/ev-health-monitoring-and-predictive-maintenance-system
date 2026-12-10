import unittest
from app import application
class VehiclePageTests(unittest.TestCase):
    def test_page(self):
        status=[]
        body=b"".join(application({"REQUEST_METHOD":"GET","PATH_INFO":"/vehicle"},lambda s,h:status.append(s)))
        self.assertEqual(status,["200 OK"])
        self.assertIn(b"Generic schematic, not a calibrated digital twin",body)
    def test_script(self):
        status=[]
        body=b"".join(application({"REQUEST_METHOD":"GET","PATH_INFO":"/vehicle.js"},lambda s,h:status.append(s)))
        self.assertEqual(status,["200 OK"])
        self.assertIn(b"function scene",body)
