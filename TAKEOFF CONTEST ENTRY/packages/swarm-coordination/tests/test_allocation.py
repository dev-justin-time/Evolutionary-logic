import os
import sys
import types

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from allocation import TaskAllocator


def _make_bot(name, specialization):
    b = types.SimpleNamespace()
    b.name = name
    b.specialization = specialization
    return b


def test_allocate_assigns_subtasks():
    alloc = TaskAllocator()
    bots = [_make_bot("bot1", "takeoff"), _make_bot("bot2", "estimate")]
    subs = ["takeoff_sheet1", "estimate_cost"]
    res = alloc.allocate(bots, subs)
    assert set(res.keys()) == set(subs)
    assert res["takeoff_sheet1"] in ("bot1", "bot2")
    assert res["estimate_cost"] in ("bot1", "bot2")


def test_failover_reassigns():
    alloc = TaskAllocator()
    assignment = {"t1": "bot1", "t2": "bot2"}
    backup = [_make_bot("backup", "takeoff")]
    out = alloc.failover(assignment, "bot1", backup)
    assert out["t1"] == "backup"
    assert out["t2"] == "bot2"
