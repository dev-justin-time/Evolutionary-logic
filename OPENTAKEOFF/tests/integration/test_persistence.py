import os
import sqlite3
import tempfile

from _helpers import load_module


def test_master_archive_persistence():
    models = load_module("models", "master-archive")
    Artifact = models.Artifact
    Tracker = None
    # Tracker lives in tracking module
    tracking = load_module("tracking", "master-archive")
    Tracker = tracking.Tracker
    with tempfile.TemporaryDirectory() as d:
        db = os.path.join(d, "archive.db")
        os.environ["ARCHIVE_DB_PATH"] = db
        t = Tracker()
        a = Artifact(id="p1", artifact_type="formula", name="f", creator="bot")
        t.create(a)
        t.update("p1", {"rating": 4.7})
        assert t.storage is not None
        got = t.storage.get_artifact("p1")
        assert got is not None
        assert got["rating"] == 4.7


def test_bot_memory_persistence():
    memory = load_module("memory", "bot-evolution")
    VectorMemory = memory.VectorMemory
    with tempfile.TemporaryDirectory() as d:
        db = os.path.join(d, "mem.db")
        m = VectorMemory(db_path=db)
        m.add([1.0, 2.0], {"x": 1})
        assert m.size() == 1
        m2 = VectorMemory(db_path=db)
        assert m2.size() == 1


def test_swarm_blackboard_persistence():
    bb = load_module("blackboard", "swarm-coordination")
    Blackboard = bb.Blackboard
    with tempfile.TemporaryDirectory() as d:
        db = os.path.join(d, "bb.db")
        b = Blackboard(db_path=db)
        b.post("topic", {"v": 5})
        b2 = Blackboard(db_path=db)
        assert b2.read("topic") == {"v": 5}


def test_feedback_monitor_persistence():
    mon = load_module("monitoring", "feedback-loop")
    Monitor = mon.Monitor
    with tempfile.TemporaryDirectory() as d:
        db = os.path.join(d, "mon.db")
        m = Monitor(db_path=db)
        m.record_execution("t", 1, 2, 10.0, 0.0)
        conn = sqlite3.connect(db)
        rows = conn.execute("SELECT COUNT(*) FROM executions").fetchone()[0]
        conn.close()
        assert rows == 1
