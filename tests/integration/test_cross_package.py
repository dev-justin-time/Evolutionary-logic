import os

from _helpers import load_module


def test_expert_to_archive_flow():
    agent = load_module("agent", "bot-evolution")
    models = load_module("models", "master-archive")
    tracking = load_module("tracking", "master-archive")
    load_all_experts = agent.load_all_experts
    Artifact = models.Artifact
    Tracker = tracking.Tracker
    experts = load_all_experts("packages/bot-evolution/configs/experts")
    assert len(experts) == 7
    tracker = Tracker()
    for bot in experts:
        art = Artifact(id=f"expert-{bot.name}", artifact_type="bot", name=bot.name, creator="system")
        art.performance = {"fitness": bot.fitness}
        tracker.create(art)
    assert len(tracker.list_all()) == 7


def test_swarm_allocation_with_bots():
    agent = load_module("agent", "bot-evolution")
    alloc_mod = load_module("allocation", "swarm-coordination")
    load_all_experts = agent.load_all_experts
    TaskAllocator = alloc_mod.TaskAllocator
    bots = load_all_experts("packages/bot-evolution/configs/experts")
    alloc = TaskAllocator()
    subs = ["takeoff_sheet1", "estimate_cost"]
    res = alloc.allocate(bots[:2], subs)
    assert set(res.keys()) == set(subs)


def test_feedback_experiment_with_monitor():
    mon = load_module("monitoring", "feedback-loop")
    ExperimentRunner = mon.ExperimentRunner
    runner = ExperimentRunner()
    runner.set_baseline({"elapsed_ms": 1000.0})
    rec = runner.run("t", 1, lambda x: x + 1, 1)
    assert rec["error"] is None
    assert runner.promote_if_better() is True
