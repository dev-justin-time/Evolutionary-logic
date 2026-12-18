"""RESTful API endpoints (framework-agnostic handlers)."""

from typing import Any, Dict, List, Optional


class RestAPI:
    def __init__(self, tracker):
        self.tracker = tracker

    def list_artifacts(self, artifact_type: Optional[str] = None, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        arts = self.tracker.list_all()
        if artifact_type:
            arts = [a for a in arts if a.artifact_type == artifact_type]
        page = arts[offset:offset + limit]
        return [{"id": a.id, "name": a.name, "type": a.artifact_type, "rating": a.rating} for a in page]

    def get_artifact(self, artifact_id: str) -> Optional[Dict[str, Any]]:
        a = self.tracker.get(artifact_id)
        if not a:
            return None
        return {"id": a.id, "name": a.name, "type": a.artifact_type, "rating": a.rating, "usage_count": a.usage_count}

    def create_artifact(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        try:
            from ..models import Artifact
        except ImportError:
            from models import Artifact
        art = Artifact(id=payload["id"], artifact_type=payload["type"], name=payload["name"], creator=payload.get("creator", "unknown"))
        self.tracker.create(art)
        return {"id": art.id, "status": "created"}

    def delete_artifact(self, artifact_id: str) -> Dict[str, Any]:
        ok = self.tracker.delete(artifact_id)
        return {"id": artifact_id, "deleted": ok}
