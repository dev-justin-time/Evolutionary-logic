"""Anomaly detection using z-score and simple thresholds."""

import math
from typing import Dict, List


class AnomalyDetector:
    def __init__(self, z_threshold: float = 3.0):
        self.z_threshold = z_threshold

    def z_scores(self, values: List[float]) -> List[float]:
        if not values:
            return []
        mean = sum(values) / len(values)
        var = sum((v - mean) ** 2 for v in values) / len(values)
        std = math.sqrt(var) if var > 0 else 1e-9
        return [(v - mean) / std for v in values]

    def detect(self, values: List[float]) -> List[int]:
        zs = self.z_scores(values)
        return [i for i, z in enumerate(zs) if abs(z) > self.z_threshold]

    def root_cause(self, metric_name: str, value: float, context: Dict) -> str:
        return f"Anomaly in {metric_name}={value}; context={context}"

    def is_anomaly(self, values: List[float], latest: float) -> bool:
        if not values:
            return False
        allv = values + [latest]
        zs = self.z_scores(allv)
        if not zs:
            return False
        return abs(zs[-1]) > self.z_threshold

    def detect_with_scores(self, values: List[float]) -> List[dict]:
        zs = self.z_scores(values)
        out = []
        for i, (v, z) in enumerate(zip(values, zs)):
            if abs(z) > self.z_threshold:
                out.append({"index": i, "value": v, "z_score": z})
        return out
