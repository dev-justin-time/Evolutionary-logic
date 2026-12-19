"""Archive analytics."""

from collections import Counter
from typing import Any, Dict, List


class Analytics:
    def __init__(self, tracker):
        self.tracker = tracker

    def total_by_type(self) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for a in self.tracker.list_all():
            counts[a.artifact_type] = counts.get(a.artifact_type, 0) + 1
        return counts

    def growth_trend(self) -> List[int]:
        # cumulative count over audit log
        return [i + 1 for i in range(len(self.tracker.audit_log))]

    def top_used(self, n: int = 5) -> List[Any]:
        return sorted(self.tracker.list_all(), key=lambda a: a.usage_count, reverse=True)[:n]

    def contribution_stats(self) -> Dict[str, int]:
        c = Counter(a.creator for a in self.tracker.list_all())
        return dict(c)

    def quality_metrics(self) -> Dict[str, float]:
        arts = self.tracker.list_all()
        if not arts:
            return {"avg_rating": 0.0, "avg_usage": 0.0}
        return {
            "avg_rating": sum(a.rating for a in arts) / len(arts),
            "avg_usage": sum(a.usage_count for a in arts) / len(arts),
        }

    def heatmap(self) -> Dict[str, Any]:
        """Heat map of artifact counts by type and rating bucket."""
        buckets = ["0-1", "1-2", "2-3", "3-4", "4-5"]
        types = sorted(set(a.artifact_type for a in self.tracker.list_all()))
        grid: Dict[str, Dict[str, int]] = {t: {b: 0 for b in buckets} for t in types}
        for a in self.tracker.list_all():
            r = a.rating
            idx = min(4, int(r))
            bucket = buckets[idx]
            grid.setdefault(a.artifact_type, {b: 0 for b in buckets})[bucket] += 1
        return {"types": types, "buckets": buckets, "grid": grid}
