"""Clash bot for conflict detection."""

try:
    from ..agent import BaseBot, Experience
except ImportError:
    from agent import BaseBot, Experience


def _polygon(item):
    """Extract a polygon (list of [x,y]) from an item, or None."""
    poly = None
    if isinstance(item, dict):
        if item.get("polygon") is not None:
            poly = item.get("polygon")
        elif item.get("points") is not None:
            poly = item.get("points")
        elif item.get("bbox"):
            bb = item.get("bbox")
            if isinstance(bb, (list, tuple)) and len(bb) == 4:
                x0, y0, x1, y1 = bb
                return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
    elif isinstance(item, (list, tuple)):
        if len(item) >= 2 and isinstance(item[1], (list, tuple, dict)):
            sub = item[1]
            if isinstance(sub, dict):
                if sub.get("polygon") is not None:
                    poly = sub.get("polygon")
                elif sub.get("points") is not None:
                    poly = sub.get("points")
                elif sub.get("bbox"):
                    bb = sub.get("bbox")
                    if isinstance(bb, (list, tuple)) and len(bb) == 4:
                        x0, y0, x1, y1 = bb
                        return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
            else:
                # item[1] might be the polygon directly
                poly = sub
        else:
            # item itself may be a polygon
            if item and isinstance(item[0], (list, tuple)):
                poly = item
    if isinstance(poly, dict):
        if poly.get("polygon") is not None:
            poly = poly.get("polygon")
        elif poly.get("points") is not None:
            poly = poly.get("points")
        elif poly.get("bbox"):
            bb = poly.get("bbox")
            if isinstance(bb, (list, tuple)) and len(bb) == 4:
                x0, y0, x1, y1 = bb
                return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
    if not poly:
        return None
    out = []
    for p in poly:
        if isinstance(p, (list, tuple)) and len(p) >= 2:
            out.append([float(p[0]), float(p[1])])
    return out if len(out) >= 3 else None


def _point_in_poly(px, py, poly):
    # ray casting
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def _seg_intersect(a1, a2, b1, b2):
    def cross(ax, ay, bx, by):
        return ax * by - ay * bx
    d1x, d1y = a2[0]-a1[0], a2[1]-a1[1]
    d2x, d2y = b2[0]-b1[0], b2[1]-b1[1]
    denom = cross(d1x, d1y, d2x, d2y)
    if abs(denom) < 1e-12:
        return False
    t = cross(b1[0]-a1[0], b1[1]-a1[1], d2x, d2y) / denom
    u = cross(b1[0]-a1[0], b1[1]-a1[1], d1x, d1y) / denom
    return 0 <= t <= 1 and 0 <= u <= 1


def _poly_overlap(polyA, polyB):
    if not polyA or not polyB:
        return False
    # point in polygon either way
    for p in polyA:
        if _point_in_poly(p[0], p[1], polyB):
            return True
    for p in polyB:
        if _point_in_poly(p[0], p[1], polyA):
            return True
    # edge intersections
    for i in range(len(polyA)):
        a1 = polyA[i]; a2 = polyA[(i+1) % len(polyA)]
        for j in range(len(polyB)):
            b1 = polyB[j]; b2 = polyB[(j+1) % len(polyB)]
            if _seg_intersect(a1, a2, b1, b2):
                return True
    return False


def _bbox(item):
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
        # support payload dict with elements/items
        if isinstance(payload, dict):
            items = payload.get("elements") or payload.get("items") or payload.get("polygons") or []
        clashes = []
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                a = items[i]
                b = items[j]
                ida = a.get("id") if isinstance(a, dict) else (a[0] if isinstance(a, (list, tuple)) and len(a) >= 1 else i)
                idb = b.get("id") if isinstance(b, dict) else (b[0] if isinstance(b, (list, tuple)) and len(b) >= 1 else j)
                pa = _polygon(a)
                pb = _polygon(b)
                hit = False
                if pa and pb:
                    hit = _poly_overlap(pa, pb)
                else:
                    hit = _overlap(_bbox(a), _bbox(b))
                if hit:
                    clashes.append({"a": ida, "b": idb, "level": "polygon" if (pa and pb) else "bbox"})
        self.memory.append(Experience(task, payload, clashes, True, 1.0))
        return clashes