"""Clash bot for conflict detection."""

try:
    from ..agent import BaseBot, Experience
except ImportError:
    from agent import BaseBot, Experience


def _bbox(item):
    # item: (id, polygon) where polygon is list of [x,y] or dict with bbox
    if isinstance(item, dict):
        bb = item.get("bbox")
        if bb:
            return bb
        poly = item.get("polygon") or item.get("points")
    elif isinstance(item, (list, tuple)):
        if len(item) >= 2 and isinstance(item[1], (list, tuple, dict)):
            poly = item[1]
            ident = item[0]
        else:
            poly = item
            ident = None
    else:
        poly = None
        ident = None
    if isinstance(poly, dict):
        bb = poly.get("bbox")
        if bb:
            return bb
        poly = poly.get("polygon") or poly.get("points")
    if not poly:
        return None
    xs = [p[0] for p in poly if isinstance(p, (list, tuple)) and len(p) >= 2]
    ys = [p[1] for p in poly if isinstance(p, (list, tuple)) and len(p) >= 2]
    if not xs:
        return None
    return (min(xs), min(ys), max(xs), max(ys))


def _overlap(a, b):
    if a is None or b is None:
        return False
    ax0, ay0, ax1, ay1 = a
    bx0, by0, bx1, by1 = b
    return not (ax1 < bx0 or bx1 < ax0 or ay1 < by0 or by1 < ay0)


class ClashBot(BaseBot):
    def __init__(self, name: str = "ClashBot", genome=None):
        super().__init__(name, "clash", genome)

    def act(self, task: str, payload):
        items = payload or []
        clashes = []
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                a = items[i]
                b = items[j]
                ida = a[0] if isinstance(a, (list, tuple)) and len(a) >= 1 else i
                idb = b[0] if isinstance(b, (list, tuple)) and len(b) >= 1 else j
                if _overlap(_bbox(a), _bbox(b)):
                    clashes.append((ida, idb))
        self.memory.append(Experience(task, payload, clashes, True, 1.0))
        return clashes