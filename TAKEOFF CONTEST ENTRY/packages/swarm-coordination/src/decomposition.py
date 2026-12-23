"""Task decomposition engine."""

from typing import Any, Dict, List


class TaskDecomposer:
    def __init__(self):
        self.templates = {
            "full building takeoff": ["foundation", "walls", "floors", "roof", "mep"],
            "takeoff": ["walls", "floors", "roof"],
        }

    def decompose(self, task: str) -> List[str]:
        low = task.lower()
        for key, parts in self.templates.items():
            if key in low:
                return list(parts)
        return ["general"]

    def dependencies(self, subtasks: List[str]) -> Dict[str, List[str]]:
        # walls depend on foundation; roof depends on walls
        deps = {s: [] for s in subtasks}
        if "walls" in subtasks and "foundation" in subtasks:
            deps["walls"].append("foundation")
        if "roof" in subtasks and "walls" in subtasks:
            deps["roof"].append("walls")
        if "mep" in subtasks and "walls" in subtasks:
            deps["mep"].append("walls")
        return deps

    def execution_order(self, subtasks: List[str]) -> List[str]:
        deps = self.dependencies(subtasks)
        ordered = []
        remaining = list(subtasks)
        while remaining:
            progressed = False
            for s in list(remaining):
                if all(d in ordered for d in deps.get(s, [])):
                    ordered.append(s)
                    remaining.remove(s)
                    progressed = True
            if not progressed:
                # cycle; append rest
                ordered.extend(remaining)
                break
        return ordered
