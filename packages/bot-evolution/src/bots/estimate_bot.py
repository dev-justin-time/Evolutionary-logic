"""Estimate bot for cost prediction."""

try:
    from ..agent import BaseBot, Experience
except ImportError:
    from agent import BaseBot, Experience


class EstimateBot(BaseBot):
    def __init__(self, name: str = "EstimateBot", genome=None):
        super().__init__(name, "estimate", genome)

    def act(self, task: str, payload):
        # payload: dict with quantity and unit_cost
        qty = payload.get("quantity", 0) if isinstance(payload, dict) else 0
        cost = payload.get("unit_cost", 0) if isinstance(payload, dict) else 0
        total = qty * cost
        self.memory.append(Experience(task, payload, total, True, 1.0))
        return total
