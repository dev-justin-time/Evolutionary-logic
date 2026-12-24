"""Result aggregation with conflict resolution."""

from typing import Any, Dict, List


class ResultAggregator:
    def __init__(self):
        self.conflicts: List[Dict[str, Any]] = []

    def merge(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        merged: Dict[str, Any] = {}
        for r in results:
            for k, v in r.items():
                if k in merged and merged[k] != v:
                    self.conflicts.append({"key": k, "values": [merged[k], v]})
                else:
                    merged[k] = v
        return merged

    def validate(self, merged: Dict[str, Any], required: List[str]) -> bool:
        return all(k in merged for k in required)

    def conflicts_found(self) -> List[Dict[str, Any]]:
        return list(self.conflicts)
