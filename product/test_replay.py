import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from replay import ROOT, load_replay, ReplayUnavailable
from app import application

class ReplayTests(unittest.TestCase):
    def test_archive_inventory(self):
        d=load_replay()
        self.assertEqual(d["summary"],{"streams":10,"records":15,"available":11,"unavailable":4,"review_flags":2,"notifications":0})
        self.assertFalse(d["new_inference"])
        self.assertFalse(d["field_validated"])
        self.assertFalse(d["original_archives_reattested"])
    def test_tamper_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"replay"
            shutil.copytree(ROOT,root)
            with (root/"battery_01.jsonl").open("ab") as f:
                f.write(b" ")
            with self.assertRaises(ReplayUnavailable):
                load_replay(root)
    def test_source_identity_and_provenance(self):
        d=load_replay()
        for s in d["streams"]:
            for r in s["rows"]:
                self.assertEqual(r["event"]["asset_id"],s["identity"]["asset_id"])
                self.assertGreater(r["origin"]["line_number"],0)
    def test_session_probability_not_physical_fault(self):
        d=load_replay()
        e=next(s for s in d["streams"] if s["id"]=="charging_05")["rows"][0]["event"]
        self.assertAlmostEqual(e["fault_probability"],0.12686798673165436)
        self.assertIn("not physical component failure",e["probability_definition"])
    def test_api(self):
        status=[]
        data=b"".join(application({"REQUEST_METHOD":"GET","PATH_INFO":"/api/replay"},lambda s,h:status.append(s)))
        self.assertEqual(status,["200 OK"])
        self.assertEqual(json.loads(data)["summary"]["records"],15)
    def test_page(self):
        status=[]
        data=b"".join(application({"REQUEST_METHOD":"GET","PATH_INFO":"/replay"},lambda s,h:status.append(s)))
        self.assertEqual(status,["200 OK"])
        self.assertIn(b"Saved results only",data)
