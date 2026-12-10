import unittest
from app import application
class MaintenancePageTests(unittest.TestCase):
    def test_page(self):
        status=[]
        body=b"".join(application({"REQUEST_METHOD":"GET","PATH_INFO":"/maintenance"},lambda s,h:status.append(s)))
        self.assertEqual(status,["200 OK"])
        self.assertIn(b"Review workflow, not fault diagnosis",body)
    def test_navigation(self):
        body=b"".join(application({"REQUEST_METHOD":"GET","PATH_INFO":"/"},lambda s,h:None))
        self.assertIn(b'href="/maintenance"',body)
