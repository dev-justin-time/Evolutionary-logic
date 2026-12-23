"""Monitoring and debugging tools."""

from typing import Any, Dict, List


class Monitor:
    def __init__(self):
        self.traces: List[Dict[str, Any]] = []
        self.metrics: Dict[str, List[float]] = {}

    def log_decision(self, bot: str, reasoning: str, action: str) -> None:
        self.traces.append({"bot": bot, "reasoning": reasoning, "action": action})

    def record_metric(self, name: str, value: float) -> None:
        self.metrics.setdefault(name, []).append(value)

    def anomaly(self, name: str, threshold: float = 3.0) -> bool:
        vals = self.metrics.get(name, [])
        if len(vals) < 3:
            return False
        mean = sum(vals) / len(vals)
        var = sum((v - mean) ** 2 for v in vals) / len(vals)
        std = var ** 0.5
        if std == 0:
            return False
        last = vals[-1]
        return abs(last - mean) > threshold * std

    def recent_traces(self, n: int = 10) -> List[Dict[str, Any]]:
        return self.traces[-n:]
