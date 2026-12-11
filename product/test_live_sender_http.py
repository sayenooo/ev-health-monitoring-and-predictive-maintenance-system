"""Synthetic CSV -> real HTTP -> application -> SQLite. No remote endpoint."""
import io
import json
import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from wsgiref.simple_server import make_server, WSGIRequestHandler
from unittest.mock import patch

import live
from app import application
from live_sender import read_samples, send, SenderError


class QuietHandler(WSGIRequestHandler):
    def log_message(self, *args):
        pass


class SenderHTTPTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = str(Path(self.tmp.name) / "live.sqlite")
        self.patch = patch.object(live, "DB", self.db)
        self.patch.start()
        self.server = make_server("127.0.0.1", 0, application, handler_class=QuietHandler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = "http://127.0.0.1:" + str(self.server.server_port)

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)
        self.patch.stop()
        self.tmp.cleanup()

    def request(self, path, method="GET", key=None, payload=None):
        headers = {}
        if key is not None:
            headers["Authorization"] = "Bearer " + key
        if payload is not None:
            headers["Content-Type"] = "application/json"
        req = Request(self.base + path, method=method, headers=headers,
                      data=None if payload is None else json.dumps(payload).encode())
        try:
            with urlopen(req, timeout=5) as res:
                return res.status, json.load(res)
        except HTTPError as exc:
            with exc:
                return exc.code, json.load(exc)

    def create(self):
        status, result = self.request("/api/live/sessions", "POST", payload={"kind": "external_unverified"})
        self.assertEqual(status, 201)
        return result

    def test_real_http_roundtrip_five_channels_and_isolation(self):
        a, b = self.create(), self.create()
        path = "/api/live/sessions/" + a["session_id"]
        other = "/api/live/sessions/" + b["session_id"]
        rows = read_samples(io.StringIO(
            "t_s,battery_v,motor_vibration_rms,inverter_temp_c,coolant_temp_c,charging_kw\n"
            "0,370,1,42,30,25\n1,371,2,43,,26\n2,372,3,44,32,27\n"))
        self.assertEqual(send(self.base, a["session_id"], a["write_key"], rows), 3)
        code, snapshot = self.request(path + "/samples", key=a["read_key"])
        self.assertEqual(code, 200)
        self.assertEqual(snapshot["samples"], [dict(row, seq=i+1) for i, row in enumerate(rows)])
        self.assertEqual(snapshot["kind"], "external_unverified")
        self.assertIs(snapshot["field_validated"], False)
        self.assertIs(snapshot["trained_model_inference"], False)
        self.assertEqual(self.request(path + "/samples", key=b["read_key"])[0], 403)
        self.assertEqual(self.request(other + "/samples", key=b["read_key"])[1]["samples"], [])
        with self.assertRaisesRegex(SenderError, "HTTP 403"):
            send(self.base, a["session_id"], b["write_key"], rows)
        with sqlite3.connect(self.db) as db:
            persisted = db.execute("SELECT seq,t,values_json FROM samples WHERE sid=? ORDER BY seq", (a["session_id"],)).fetchall()
            self.assertEqual([(seq,t,json.loads(raw)) for seq,t,raw in persisted],
                             [(i+1,row["t_s"],row["values"]) for i,row in enumerate(rows)])
            self.assertEqual(db.execute("SELECT count(*) FROM samples WHERE sid=?", (b["session_id"],)).fetchone()[0], 0)
        self.assertEqual(self.request(path, "DELETE", a["write_key"])[0], 200)
        self.assertEqual(self.request(path + "/samples", key=a["read_key"])[0], 404)
        with sqlite3.connect(self.db) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM samples").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT count(*) FROM sessions").fetchone()[0], 1)

    def test_repeated_csv_stops_without_duplicate(self):
        s = self.create()
        rows = read_samples(io.StringIO("t_s,battery_v\n0,370\n"))
        self.assertEqual(send(self.base,s["session_id"],s["write_key"],rows), 1)
        with self.assertRaisesRegex(SenderError, "HTTP 400"):
            send(self.base,s["session_id"],s["write_key"],rows)
        path = "/api/live/sessions/" + s["session_id"] + "/samples"
        self.assertEqual(len(self.request(path,key=s["read_key"])[1]["samples"]),1)
