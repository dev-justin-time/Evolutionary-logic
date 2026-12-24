import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from monitoring import ExperimentRunner


def test_experiment_runner_success():
    runner = ExperimentRunner()
    runner.set_baseline({"elapsed_ms": 1000.0})
    rec = runner.run("t", 1, lambda x: x + 1, 1)
    assert rec["error"] is None
    assert rec["outputs"] == 2
    cmp = runner.compare()
    assert cmp["runs"] == 1
    assert cmp["errors"] == 0


def test_promote_if_better():
    runner = ExperimentRunner()
    runner.set_baseline({"elapsed_ms": 1000.0})
    runner.run("t", 1, lambda x: x, 1)
    # fast enough? elapsed ~0 < 1000, improved True
    assert runner.promote_if_better() is True
