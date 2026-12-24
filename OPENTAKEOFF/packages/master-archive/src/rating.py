"""Automated rating engine with decay and weighting."""

from datetime import datetime, timedelta
from typing import List

try:
    from .models import Artifact
except ImportError:
    from models import Artifact


class RatingEngine:
    def __init__(self):
        self.weights = {"performance": 0.4, "usage": 0.3, "feedback": 0.2, "maintainability": 0.1}

    def rate(self, artifact: Artifact) -> float:
        perf = sum(artifact.performance.values()) / len(artifact.performance) if artifact.performance else 0.0
        usage_score = min(1.0, artifact.usage_count / 100.0)
        feedback = artifact.rating
        maint = 1.0
        score = (
            self.weights["performance"] * perf
            + self.weights["usage"] * usage_score
            + self.weights["feedback"] * feedback
            + self.weights["maintainability"] * maint
        )
        artifact.rating = round(score * 5, 2)
        return artifact.rating

    def decay(self, artifacts: List[Artifact], days_unused: int = 30) -> None:
        cutoff = datetime.utcnow() - timedelta(days=days_unused)
        for a in artifacts:
            # simple: reduce rating slightly if low usage
            if a.usage_count == 0:
                a.rating = max(0.0, a.rating - 0.1)

    def weighted_rating(self, ratings: List[float], weights: List[float]) -> float:
        if not ratings:
            return 0.0
        total_w = sum(weights) or 1.0
        return sum(r * w for r, w in zip(ratings, weights)) / total_w

    def check_promotion_threshold(self, artifact: Artifact, threshold: float = 4.5, min_usage: int = 100) -> bool:
        """Return True if artifact should be promoted to shared memory."""
        return artifact.rating >= threshold and artifact.usage_count >= min_usage


def check_promotion_threshold(artifact: Artifact, threshold: float = 4.5, min_usage: int = 100) -> bool:
    """Module-level helper for promotion gating."""
    return artifact.rating >= threshold and artifact.usage_count >= min_usage
