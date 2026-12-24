"""Takeoff bot specializing in polygon detection and quantification."""

try:
    from ..agent import BaseBot, Experience
except ImportError:
    from agent import BaseBot, Experience


class TakeoffBot(BaseBot):
    def __init__(self, name: str = "TakeoffBot", genome=None):
        super().__init__(name, "takeoff", genome)

    def act(self, task: str, payload):
        # payload: list of polygons; return total area
        total = 0.0
        for poly in payload or []:
            n = len(poly)
            if n < 3:
                continue
            s = 0.0
            for i in range(n):
                x1, y1 = poly[i]
                x2, y2 = poly[(i + 1) % n]
                s += x1 * y2 - x2 * y1
            total += abs(s) / 2.0
        self.memory.append(Experience(task, payload, total, True, 1.0))
        return total
