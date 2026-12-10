"""Durable sparse observation history; no continuous episode semantics."""
from contextlib import closing
from copy import deepcopy
import json
import sqlite3

from healthcar.episode_journal import _canonical, _digest
from healthcar.warning_replay import WarningTracker


def append_sparse_batch(path, rows):
    """Append ordered observations atomically, revalidating committed history.

    A latest exact retry is a no-op. Other duplicates/reversed per-source
    clocks fail. No cross-source chronological continuity is inferred.
    """
    tracker = WarningTracker("sparse")
    last = None
    count = 0
    with closing(sqlite3.connect(path, isolation_level=None)) as db:
        db.execute("PRAGMA synchronous=FULL")
        db.execute("BEGIN IMMEDIATE")
        try:
            db.execute("CREATE TABLE IF NOT EXISTS sparse_events (seq INTEGER PRIMARY KEY, digest TEXT UNIQUE NOT NULL, input TEXT NOT NULL, output TEXT NOT NULL)")
            for seq, digest, raw, output in db.execute("SELECT seq,digest,input,output FROM sparse_events ORDER BY seq"):
                row = json.loads(raw)
                expected = tracker.accept(row)
                count += 1
                if seq != count or digest != _digest(row) or raw != _canonical(row) or output != _canonical(expected):
                    raise ValueError("stored sparse journal mismatch")
                last = digest
            for row in rows:
                digest = _digest(row)
                if digest == last:
                    continue
                if db.execute("SELECT 1 FROM sparse_events WHERE digest=?", (digest,)).fetchone():
                    raise ValueError("non-latest duplicate observation")
                event = tracker.accept(row)
                count += 1
                db.execute("INSERT INTO sparse_events VALUES(?,?,?,?)",
                           (count, digest, _canonical(row), _canonical(event)))
                last = digest
            result = [json.loads(x[0]) for x in db.execute("SELECT output FROM sparse_events ORDER BY seq")]
            db.commit()
            return result
        except BaseException:
            db.rollback()
            raise
