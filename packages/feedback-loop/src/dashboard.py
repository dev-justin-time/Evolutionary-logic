"""Optimization dashboard data."""

from typing import Any, Dict


class Dashboard:
    def __init__(self, monitor, engine, detector):
        self.monitor = monitor
        self.engine = engine
        self.detector = detector

    def snapshot(self) -> Dict[str, Any]:
        return {
            "executions": len(self.monitor.executions),
            "health": self.monitor.health,
            "pipeline": self.engine.pipeline_status(),
            "metrics": {k: list(v)[-5:] for k, v in self.monitor.metrics.items()},
        }

    def impact_metrics(self) -> Dict[str, Any]:
        return {
            "time_saved_ms": 0.0,
            "cost_reduced": 0.0,
            "errors_prevented": 0,
        }
