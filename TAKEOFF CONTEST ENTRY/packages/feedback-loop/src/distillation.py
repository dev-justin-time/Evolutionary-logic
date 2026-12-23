"""Knowledge distillation pipeline."""

from typing import Any, Dict, List


class Distiller:
    def __init__(self):
        self.rules: List[Dict[str, Any]] = []

    def extract_patterns(self, executions: List[dict]) -> List[Dict[str, Any]]:
        patterns = []
        # Find most common task_type
        counts: Dict[str, int] = {}
        for e in executions:
            counts[e.get("task_type", "")] = counts.get(e.get("task_type", ""), 0) + 1
        for task, c in counts.items():
            if c > 2:
                patterns.append({"pattern": f"frequent_task:{task}", "count": c})
        return patterns

    def distill(self, patterns: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [{"rule": p["pattern"], "apply_to": "all_bots"} for p in patterns]

    def share(self, distilled: List[Dict[str, Any]]) -> None:
        self.rules.extend(distilled)
