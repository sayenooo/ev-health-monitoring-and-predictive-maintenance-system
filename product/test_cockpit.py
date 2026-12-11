import unittest
from app import application
class CockpitTests(unittest.TestCase):
    def test_route(self):
        status=[]
        b=b"".join(application({"PATH_INFO":"/cockpit","REQUEST_METHOD":"GET"},lambda s,h:status.append(s)))
        self.assertEqual(status,["200 OK"])
        for needle in (b'HealthCar | Vehicle cockpit',b'id="components"',b'id="sample"',b'/reports.js',b'/vehicle.js',b'No commands are sent to a vehicle'):
            self.assertIn(needle,b)
