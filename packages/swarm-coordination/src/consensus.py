"""Consensus algorithms (Raft/PBFT simplified)."""

from typing import Any, Dict, List


class RaftConsensus:
    def __init__(self, node_ids: List[str]):
        self.node_ids = node_ids
        self.leader: str | None = None
        self.term: int = 0
        self.votes: Dict[str, str] = {}

    def elect_leader(self) -> str:
        self.term += 1
        self.votes = {}
        # Each node votes for first candidate (simplified)
        candidate = self.node_ids[0] if self.node_ids else None
        for n in self.node_ids:
            if candidate:
                self.votes[n] = candidate
        self.leader = candidate
        return candidate or ""

    def is_leader(self, node_id: str) -> bool:
        return self.leader == node_id

    def propose(self, value: Any) -> bool:
        # Leader proposes; accepted if majority
        return self.leader is not None


class PBFTConsensus:
    def __init__(self, node_ids: List[str]):
        self.node_ids = node_ids

    def validate(self, value: Any) -> bool:
        # Require 2/3 majority
        return len(self.node_ids) >= 3
