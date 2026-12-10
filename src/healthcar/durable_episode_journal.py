"""Transactional, single-stream storage for the opt-in episode journal."""
from contextlib import closing
import json
import sqlite3

from healthcar.episode_journal import EpisodeJournal, _canonical


def append_batch(path, rows, *, max_gap, clear_after=2):
    """Atomically append an ordered batch and verify the full stored history.

    A caller can resume from the last committed event. Identical latest-event
    retries are no-ops. The database is local trusted storage, not a signature
    or a guarantee against deliberate alteration of all stored data.
    """
    policy = _canonical({"max_gap": max_gap, "clear_after": clear_after})
    journal = EpisodeJournal(max_gap=max_gap, clear_after=clear_after)
    with closing(sqlite3.connect(path, isolation_level=None)) as db:
        db.execute("PRAGMA synchronous=FULL")
        db.execute("BEGIN IMMEDIATE")
        try:
            db.execute("CREATE TABLE IF NOT EXISTS policy (id INTEGER PRIMARY KEY CHECK(id=1), value TEXT NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS events (seq INTEGER PRIMARY KEY, input TEXT NOT NULL, output TEXT NOT NULL)")
            stored = db.execute("SELECT value FROM policy WHERE id=1").fetchone()
            if stored is None:
                db.execute("INSERT INTO policy VALUES(1, ?)", (policy,))
            elif stored[0] != policy:
                raise ValueError("journal policy changed")
            for seq, raw, out in db.execute("SELECT seq,input,output FROM events ORDER BY seq"):
                row = json.loads(raw)
                event, added = journal.accept(row)
                if not added or event["sequence"] != seq or _canonical(row) != raw or _canonical(event) != out:
                    raise ValueError("stored journal replay mismatch")
            for row in rows:
                event, added = journal.accept(row)
                if added:
                    db.execute("INSERT INTO events VALUES(?,?,?)",
                               (event["sequence"], _canonical(row), _canonical(event)))
            result = [json.loads(row[0]) for row in db.execute("SELECT output FROM events ORDER BY seq")]
            db.commit()
            return result
        except BaseException:
            db.rollback()
            raise
