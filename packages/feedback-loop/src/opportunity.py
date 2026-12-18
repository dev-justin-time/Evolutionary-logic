"""Optimization opportunity identification."""

from typing import Any, Dict, List


class OpportunityIdentifier:
    def __init__(self):
        self.proposals: List[Dict[str, Any]] = []

    def analyze(self, monitor) -> List[Dict[str, Any]]:
        props = []
        for name in ["elapsed_ms"]:
            pass
        # Look at execution metrics by task type
        by_task: Dict[str, List[float]] = {}
        for e in monitor.executions:
            by_task.setdefault(e["task_type"], []).append(e["elapsed_ms"])
        for task, vals in by_task.items():
            if vals:
                avg = sum(vals) / len(vals)
                if avg > 1000:
                    props.append({
                        "task": task,
                        "issue": "slow execution",
                        "avg_ms": avg,
                        "impact": "high",
                        "suggestion": f"Optimize {task} path",
                    })
        self.proposals = props
        return props

    def prioritize(self, proposals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        order = {"high": 0, "medium": 1, "low": 2}
        return sorted(proposals, key=lambda p: order.get(p.get("impact", "low"), 2))
