"""Continuous performance tracking."""

import json
import os
import sqlite3
from collections import defaultdict, deque
from typing import Any, Dict, List


class Monitor:
    def __init__(self, maxlen: int = 1000, db_path: str | None = None):
        self.executions: deque = deque(maxlen=maxlen)
        self.metrics: Dict[str, deque] = defaultdict(lambda: deque(maxlen=maxlen))
        self.health: Dict[str, float] = {}
        if db_path is None:
            db_path = os.getenv("OPENTAKEOFF_DB_PATH", os.getenv("FEEDBACK_DB_PATH", ""))
        self.db_path = db_path or ""
        if self.db_path:
            try:
                conn = sqlite3.connect(self.db_path)
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS executions (id INTEGER PRIMARY KEY AUTOINCREMENT, task_type TEXT, inputs_json TEXT, outputs_json TEXT, elapsed_ms REAL, resources REAL, error TEXT)"
                )
                conn.commit()
                conn.close()
            except Exception:
                self.db_path = ""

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
        if self.db_path:
            try:
                conn = sqlite3.connect(self.db_path)
                conn.execute(
                    "INSERT INTO executions (task_type, inputs_json, outputs_json, elapsed_ms, resources, error) VALUES (?, ?, ?, ?, ?, ?)",
                    (task_type, json.dumps(inputs, default=str), json.dumps(outputs, default=str), elapsed_ms, resources, error),
                )
                conn.commit()
                conn.close()
            except Exception:
                pass

    def record_feedback(self, task_id: str, rating: float, correction: Any = None) -> None:
        self.metrics["feedback.rating"].append(rating)

    def record_health(self, cpu: float, gpu: float, memory: float, latency: float, error_rate: float) -> None:
        self.health = {"cpu": cpu, "gpu": gpu, "memory": memory, "latency": latency, "error_rate": error_rate}

    def series(self, name: str) -> List[float]:
        return list(self.metrics.get(name, []))

    def recent(self, n: int = 20) -> List[dict]:
        return list(self.executions)[-n:]


class ExperimentRunner:
    """Run experiments in a sandbox and compare to baseline."""

    def __init__(self, monitor: "Monitor" = None):
        self.monitor = monitor or Monitor()
        self.sandbox: List[dict] = []
        self.baseline: dict = {}

    def set_baseline(self, metrics: dict) -> None:
        self.baseline = dict(metrics)

    def run(self, task_type: str, inputs, fn, *args, **kwargs) -> dict:
        import time
        start = time.time()
        try:
            out = fn(*args, **kwargs)
            err = None
        except Exception as e:  # noqa: BLE001
            out = None
            err = str(e)
        elapsed = (time.time() - start) * 1000.0
        record = {
            "task_type": task_type,
            "inputs": inputs,
            "outputs": out,
            "elapsed_ms": elapsed,
            "error": err,
            "sandbox": True,
        }
        self.sandbox.append(record)
        self.monitor.record_execution(task_type, inputs, out, elapsed, 0.0, err)
        return record

    def compare(self) -> dict:
        if not self.sandbox:
            return {"status": "no_runs"}
        avg = sum(r["elapsed_ms"] for r in self.sandbox) / len(self.sandbox)
        base = self.baseline.get("elapsed_ms", avg)
        return {
            "runs": len(self.sandbox),
            "avg_elapsed_ms": avg,
            "baseline_elapsed_ms": base,
            "improved": avg < base,
            "errors": sum(1 for r in self.sandbox if r["error"]),
        }

    def promote_if_better(self, threshold_gain: float = 0.0) -> bool:
        c = self.compare()
        return bool(c.get("improved")) and c.get("errors", 1) == 0
