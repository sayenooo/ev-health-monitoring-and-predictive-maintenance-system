"""Real child-process crash, synthetic canonical source records only."""
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys

from healthcar.component_results import adapt_result, TASKS
from healthcar.durable_episode_journal import append_batch
from healthcar.episode_journal import replay_episode_journal

ROOT=Path(__file__).resolve().parents[1]

def row(t,review=False,notice=False,available=True):
    s=TASKS["voltage_monitoring"]
    raw={k:getattr(s,k) for k in ("component","target","unit","horizon_unit","time_basis","asset_type")}
    raw.update(task="voltage_monitoring",asset_id="fixture",source_id="synthetic",
        evidence_domain="synthetic",horizon=0,as_of=t,observed=350 if available else None,
        estimate=351 if available else None,interval=None,
        data_quality=s.valid_quality if available else "missing_input",
        model="ridge" if available else None,model_version="v1" if available else None,
        review=review,notification=notice,recommendation="original",fault_probability=None)
    return adapt_result(raw)

def records():
    return [row(0,True,True),row(10,True),row(20),row(30,available=False),
            row(40),row(70),row(80),row(90),row(100,True,True)]

CHILD="""import json, os, sys
from healthcar.durable_episode_journal import append_batch
path, mode = sys.argv[1:]
rows = json.load(sys.stdin)
def interrupted():
    yield rows[0]
    os._exit(73)  # after a real SQL INSERT, before commit
if mode == 'before_commit':
    append_batch(path, interrupted(), max_gap=10)
elif mode == 'after_commit':
    append_batch(path, rows, max_gap=10)
    os._exit(74)
else:
    raise ValueError(mode)
"""

def invoke(p,rows,mode):
    env=dict(os.environ)
    env["PYTHONPATH"]=str(ROOT/"src")+os.pathsep+env.get("PYTHONPATH","")
    return subprocess.run([sys.executable,"-c",CHILD,str(p),mode],
        input=json.dumps(rows),text=True,capture_output=True,env=env,timeout=30)

def check_db(p,n):
    with sqlite3.connect(p) as db:
        assert db.execute("PRAGMA integrity_check").fetchall()==[("ok",)]
        assert db.execute("SELECT COUNT(*) FROM events").fetchone()==(n,)

def test_crash_before_commit_recovers_unresolved_episode(tmp_path):
    rows=records();p=tmp_path/"journal.sqlite"
    prefix=append_batch(p,rows[:3],max_gap=10)
    assert invoke(p,rows[3:],"before_commit").returncode==73
    check_db(p,3)
    assert append_batch(p,[],max_gap=10)==prefix
    got=append_batch(p,rows[3:],max_gap=10)
    expected=replay_episode_journal(rows,max_gap=10)[1]
    assert got==expected
    assert [v["transition"] for v in got]==["review_opened","review_continues",
        "reassessing","suspended_unavailable","reassessing","suspended_gap",
        "reassessing","review_closed","review_opened"]
    assert sum(v["original_notification"] for v in got)==2
    assert got[0]["episode_id"]==got[7]["episode_id"]!=got[8]["episode_id"]
    check_db(p,len(rows))

def test_crash_after_commit_and_latest_event_retry(tmp_path):
    rows=records();p=tmp_path/"journal.sqlite"
    append_batch(p,rows[:3],max_gap=10)
    assert invoke(p,rows[3:],"after_commit").returncode==74
    check_db(p,len(rows))
    got=append_batch(p,[rows[-1]],max_gap=10)
    assert got==replay_episode_journal(rows,max_gap=10)[1]
    check_db(p,len(rows))
