import unittest
from app import application
class WorkspaceTests(unittest.TestCase):
    def get(self,path):
        status=[]
        body=b"".join(application({"REQUEST_METHOD":"GET","PATH_INFO":path},lambda s,h:status.append(s)))
        self.assertEqual(status,["200 OK"])
        return body
    def test_shared_shell_all_modules(self):
        for p in ["/","/vehicle","/live","/maintenance","/ml","/replay","/account","/guide","/models","/reports","/alerts","/fleet"]:
            with self.subTest(p=p):
                body=self.get(p)
                self.assertIn(b'class="hc-shell"',body)
                self.assertIn(b'href="/workspace.css"',body)
                self.assertIn(b'href="/studio.css"',body)
                self.assertIn(b"studio-workspace",body)
                self.assertIn(b'href="/driver"',body)
                self.assertIn(b'src="/workspace.js"',body)
                self.assertEqual(body.count(b'src="/garage.js"'),1)
                self.assertIn(('href="'+p+'" aria-current="page"').encode(),body)
    def test_dashboard_preserves_analysis(self):
        body=self.get("/")
        self.assertIn(b'id="hc-components"',body)
        self.assertIn(b'Analyze telemetry',body)
        self.assertIn(b'id="garage"',body)
    def test_assets(self):
        self.assertIn(b'.hc-shell',self.get("/workspace.css"))
        self.assertIn(b'function summarize',self.get("/workspace.js"))
