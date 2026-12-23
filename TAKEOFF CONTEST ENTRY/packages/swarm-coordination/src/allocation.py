"""Dynamic task allocation via bidding."""

from typing import Any, Dict, List


class TaskAllocator:
    def __init__(self):
        self.load: Dict[str, float] = {}

    def bid(self, bot, subtask: str) -> float:
        # higher is better
        spec = getattr(bot, "specialization", "")
        load = self.load.get(getattr(bot, "name", ""), 0.0)
        score = 1.0
        if spec and spec in subtask:
            score += 0.5
        score -= load * 0.1
        return score

    def allocate(self, bots: List[Any], subtasks: List[str], state: Dict[str, float] | None = None) -> Dict[str, Any]:
        load = state if state is not None else self.load
        assignment = {}
        for st in subtasks:
            if not bots:
                assignment[st] = None
                continue
            best = max(bots, key=lambda b: self.bid(b, st))
            assignment[st] = getattr(best, "name", None)
            load[getattr(best, "name", "")] = load.get(getattr(best, "name", ""), 0.0) + 1.0
        if state is None:
            self.load = load
        return assignment

    def failover(self, assignment: Dict[str, Any], failed_bot: str, backup_bots: List[Any]) -> Dict[str, Any]:
        for st, bot_name in list(assignment.items()):
            if bot_name == failed_bot:
                if backup_bots:
                    assignment[st] = getattr(backup_bots[0], "name", None)
        return assignment


def allocate_stateless(bots: List[Any], subtasks: List[str]) -> Dict[str, Any]:
    """Stateless allocation that does not mutate shared state."""
    alloc = TaskAllocator()
    return alloc.allocate(bots, subtasks, state={})
