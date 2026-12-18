"""Clash bot for conflict detection."""

try:
    from ..agent import BaseBot, Experience
except ImportError:
    from agent import BaseBot, Experience


class ClashBot(BaseBot):
    def __init__(self, name: str = "ClashBot", genome=None):
        super().__init__(name, "clash", genome)

    def act(self, task: str, payload):
        # payload: list of (id, polygon) items; detect overlaps by bounding box
        clashes = []
        items = payload or []
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                a = items[i]
                b = items[j]
                # simple: always flag as potential clash placeholder
                clashes.append((a[0] if isinstance(a, (list, tuple)) else i, b[0] if isinstance(b, (list, tuple)) else j))
        self.memory.append(Experience(task, payload, clashes, True, 1.0))
        return clashes
