"""GraphQL schema and resolvers (simplified)."""

from typing import Any, Dict, List, Optional


class GraphQLAPI:
    def __init__(self, tracker):
        self.tracker = tracker

    def query(self, query_str: str) -> Dict[str, Any]:
        # Very simple: return all artifacts
        arts = self.tracker.list_all()
        return {"data": {"artifacts": [{"id": a.id, "name": a.name} for a in arts]}}

    def mutate_create(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        try:
            from ..models import Artifact
        except ImportError:
            from models import Artifact
        art = Artifact(id=payload["id"], artifact_type=payload.get("type", "generic"), name=payload["name"], creator=payload.get("creator", "unknown"))
        self.tracker.create(art)
        return {"artifact": {"id": art.id}}
