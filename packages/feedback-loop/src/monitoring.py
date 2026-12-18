"""Continuous performance tracking."""

from collections import defaultdict, deque
from typing import Any, Dict, List


class Monitor:
    def __init__(self, maxlen: int = 1000):
        self.executions: deque = deque(maxlen=maxlen)
        self.metrics: Dict[str, deque] = defaultdict(lambda: deque(maxlen=maxlen))
        self.health: Dict[str, float] = {}

    def record_execution(self, task_type: str, inputs: Any, outputs: Any, elapsed_ms: float, resources: float, error: str | None = None) -> None:
        self.executions.append({
            "task_type": task_type,
            "inputs": inputs,
            "outputs": outputs,
            "elapsed_ms": elapsed_ms,
            "resources": resources,
            "error": error,
        })
        self.metrics[f"{task_type}.elapsed_ms"].append(elapsed_ms)
        self.metrics[f"{task_type}.resources"].append(resources)

    def record_feedback(self, task_id: str, rating: float, correction: Any = None) -> None:
        self.metrics["feedback.rating"].append(rating)

    def record_health(self, cpu: float, gpu: float, memory: float, latency: float, error_rate: float) -> None:
        self.health = {"cpu": cpu, "gpu": gpu, "memory": memory, "latency": latency, "error_rate": error_rate}

    def series(self, name: str) -> List[float]:
        return list(self.metrics.get(name, []))

    def recent(self, n: int = 20) -> List[dict]:
        return list(self.executions)[-n:]
