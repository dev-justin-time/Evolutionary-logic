"""Swarm pattern library."""

from typing import Any, Dict, List


class SwarmMemory:
    def __init__(self):
        self.patterns: List[Dict[str, Any]] = []

    def store(self, pattern: Dict[str, Any]) -> None:
        self.patterns.append(pattern)

    def find(self, task_type: str) -> List[Dict[str, Any]]:
        return [p for p in self.patterns if p.get("task_type") == task_type]

    def best_pattern(self, task_type: str) -> Dict[str, Any] | None:
        candidates = self.find(task_type)
        if not candidates:
            return None
        return max(candidates, key=lambda p: p.get("success_rate", 0.0))

    def evolve(self, pattern: Dict[str, Any], success: bool) -> None:
        for p in self.patterns:
            if p.get("id") == pattern.get("id"):
                p["success_rate"] = (p.get("success_rate", 0.0) + (1.0 if success else 0.0)) / 2
                p["uses"] = p.get("uses", 0) + 1
