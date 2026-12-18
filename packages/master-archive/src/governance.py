"""Archive governance: retention, deletion, access control."""

from datetime import datetime, timedelta
from typing import Any, Dict, List


class Governance:
    def __init__(self, tracker):
        self.tracker = tracker
        self.retention_days = 180
        self.deletion_requests: List[Dict[str, Any]] = []

    def retention_policy(self, days: int) -> None:
        self.retention_days = days

    def auto_archive(self) -> List[str]:
        # placeholder: archive unused artifacts
        return []

    def request_deletion(self, artifact_id: str, requester: str) -> None:
        self.deletion_requests.append({"id": artifact_id, "requester": requester, "status": "pending"})

    def approve_deletion(self, artifact_id: str) -> bool:
        for req in self.deletion_requests:
            if req["id"] == artifact_id:
                req["status"] = "approved"
                self.tracker.delete(artifact_id)
                return True
        return False

    def set_visibility(self, artifact_id: str, visibility: str) -> bool:
        art = self.tracker.get(artifact_id)
        if art:
            art.visibility = visibility
            return True
        return False

    def gdpr_delete(self, creator: str) -> List[str]:
        deleted = []
        for a in list(self.tracker.list_all()):
            if a.creator == creator:
                self.tracker.delete(a.id)
                deleted.append(a.id)
        return deleted
