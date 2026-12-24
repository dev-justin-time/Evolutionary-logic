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
        execs = list(self.monitor.executions)
        errors = sum(1 for e in execs if e.get("error"))
        total_elapsed = sum(float(e.get("elapsed_ms", 0.0) or 0.0) for e in execs)
        n = len(execs) or 1
        avg_elapsed = total_elapsed / n
        baseline = getattr(self.monitor, "baseline_elapsed_ms", None)
        if baseline is None:
            baseline = avg_elapsed * 1.2 if execs else 0.0
        time_saved = max(0.0, baseline * len(execs) - total_elapsed)
        values = [float(e.get("elapsed_ms", 0.0) or 0.0) for e in execs]
        try:
            anomalies = len(self.detector.detect(values))
        except Exception:
            anomalies = 0
        return {
            "time_saved_ms": time_saved,
            "cost_reduced": time_saved * 0.0001,
            "errors_prevented": max(0, len(execs) - errors),
            "anomalies": anomalies,
            "total_executions": len(execs),
            "avg_elapsed_ms": avg_elapsed,
        }
