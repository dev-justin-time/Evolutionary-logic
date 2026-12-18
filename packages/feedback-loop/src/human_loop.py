"""Human-in-the-loop validation."""

from typing import Any, Dict, List


class HumanLoop:
    def __init__(self):
        self.pending: List[Dict[str, Any]] = []
        self.decisions: List[Dict[str, Any]] = []

    def submit(self, proposal: Dict[str, Any], explanation: str) -> None:
        self.pending.append({"proposal": proposal, "explanation": explanation, "status": "pending"})

    def approve(self, index: int) -> None:
        if 0 <= index < len(self.pending):
            self.pending[index]["status"] = "approved"
            self.decisions.append(self.pending[index])

    def reject(self, index: int, reason: str = "") -> None:
        if 0 <= index < len(self.pending):
            self.pending[index]["status"] = "rejected"
            self.pending[index]["reason"] = reason
            self.decisions.append(self.pending[index])

    def pending_count(self) -> int:
        return sum(1 for p in self.pending if p["status"] == "pending")
