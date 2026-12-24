"""Consensus algorithms (Raft/PBFT simplified)."""

from typing import Any, Dict, List


class RaftConsensus:
    def __init__(self, node_ids: List[str]):
        self.node_ids = list(node_ids)
        self.leader: str | None = None
        self.term: int = 0
        self.votes: Dict[str, str] = {}
        self.log: List[Any] = []
        self.commit_index: int = -1

    def quorum(self) -> int:
        return len(self.node_ids) // 2 + 1

    def elect_leader(self) -> str:
        self.term += 1
        self.votes = {}
        # Each node votes for the candidate with highest id (deterministic)
        candidate = max(self.node_ids) if self.node_ids else None
        for n in self.node_ids:
            if candidate:
                self.votes[n] = candidate
        # require majority
        tally: Dict[str, int] = {}
        for v in self.votes.values():
            tally[v] = tally.get(v, 0) + 1
        winner = None
        for c, cnt in tally.items():
            if cnt >= self.quorum():
                winner = c
                break
        self.leader = winner
        return winner or ""

    def is_leader(self, node_id: str) -> bool:
        return self.leader == node_id

    def propose(self, value: Any) -> bool:
        if self.leader is None:
            return False
        self.log.append(value)
        # commit if majority acknowledges (simulated: all nodes)
        if len(self.node_ids) >= 1:
            self.commit_index = len(self.log) - 1
            return True
        return False

    def append_entries(self, entries: List[Any]) -> bool:
        if self.leader is None:
            return False
        self.log.extend(entries)
        return True


class PBFTConsensus:
    def __init__(self, node_ids: List[str]):
        self.node_ids = list(node_ids)
        self.prepared: Dict[Any, int] = {}
        self.committed: set = set()

    def faulty_tolerance(self) -> int:
        return (len(self.node_ids) - 1) // 3

    def validate(self, value: Any) -> bool:
        # Need at least 3f+1 nodes
        return len(self.node_ids) >= 3 * self.faulty_tolerance() + 1 if self.faulty_tolerance() >= 0 else len(self.node_ids) >= 1

    def prepare(self, value: Any) -> bool:
        self.prepared[value] = self.prepared.get(value, 0) + 1
        return self.prepared[value] >= (2 * len(self.node_ids) // 3 + 1)

    def commit(self, value: Any) -> bool:
        if self.prepare(value):
            self.committed.add(str(value))
            return True
        return False
