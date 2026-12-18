"""Artifact creation and modification tracking."""

from typing import Any, Dict, List
try:
    from .models import Artifact
except ImportError:
    from models import Artifact


class Tracker:
    def __init__(self):
        self.artifacts: Dict[str, Artifact] = {}
        self.audit_log: List[Dict[str, Any]] = []

    def create(self, artifact: Artifact) -> Artifact:
        self.artifacts[artifact.id] = artifact
        self.audit_log.append({"action": "create", "id": artifact.id, "creator": artifact.creator})
        return artifact

    def update(self, artifact_id: str, changes: Dict[str, Any]) -> Artifact | None:
        art = self.artifacts.get(artifact_id)
        if not art:
            return None
        for k, v in changes.items():
            if hasattr(art, k):
                setattr(art, k, v)
        art.version += 1
        art.history.append({"version": art.version, "changes": changes})
        self.audit_log.append({"action": "update", "id": artifact_id, "changes": changes})
        return art

    def delete(self, artifact_id: str) -> bool:
        if artifact_id in self.artifacts:
            del self.artifacts[artifact_id]
            self.audit_log.append({"action": "delete", "id": artifact_id})
            return True
        return False

    def get(self, artifact_id: str) -> Artifact | None:
        return self.artifacts.get(artifact_id)

    def list_all(self) -> List[Artifact]:
        return list(self.artifacts.values())
