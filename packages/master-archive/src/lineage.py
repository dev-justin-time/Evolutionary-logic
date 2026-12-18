"""Artifact dependency tracking."""

from typing import Any, Dict, List


class LineageTracker:
    def __init__(self):
        self.parents: Dict[str, List[str]] = {}
        self.children: Dict[str, List[str]] = {}

    def link(self, child: str, parent: str) -> None:
        self.parents.setdefault(child, []).append(parent)
        self.children.setdefault(parent, []).append(child)

    def ancestors(self, artifact_id: str) -> List[str]:
        result = []
        stack = list(self.parents.get(artifact_id, []))
        while stack:
            p = stack.pop()
            if p not in result:
                result.append(p)
                stack.extend(self.parents.get(p, []))
        return result

    def descendants(self, artifact_id: str) -> List[str]:
        result = []
        stack = list(self.children.get(artifact_id, []))
        while stack:
            c = stack.pop()
            if c not in result:
                result.append(c)
                stack.extend(self.children.get(c, []))
        return result

    def impact(self, artifact_id: str) -> List[str]:
        return self.descendants(artifact_id)
