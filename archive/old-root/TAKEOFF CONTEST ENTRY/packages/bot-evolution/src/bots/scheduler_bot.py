"""Scheduler bot for timeline optimization."""

try:
    from ..agent import BaseBot, Experience
except ImportError:
    from agent import BaseBot, Experience


class SchedulerBot(BaseBot):
    def __init__(self, name: str = "SchedulerBot", genome=None):
        super().__init__(name, "scheduler", genome)

    def act(self, task: str, payload):
        # payload: list of task durations; return total
        durations = payload or []
        total = sum(durations)
        self.memory.append(Experience(task, payload, total, True, 1.0))
        return total
