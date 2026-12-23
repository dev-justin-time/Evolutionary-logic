"""Multi-bot collaboration protocols."""

from typing import Any, Dict, List


class Swarm:
    def __init__(self):
        self.members: List[Any] = []
        self.blackboard: Dict[str, Any] = {}

    def add_member(self, bot: Any) -> None:
        self.members.append(bot)

    def post(self, topic: str, data: Any) -> None:
        self.blackboard[topic] = data

    def read(self, topic: str) -> Any:
        return self.blackboard.get(topic)

    def decompose_task(self, task: str) -> List[str]:
        # Simple decomposition by keywords.
        parts = []
        for key in ["foundation", "walls", "floors", "roof", "mep"]:
            if key in task.lower():
                parts.append(key)
        if not parts:
            parts = ["general"]
        return parts

    def assign(self, subtasks: List[str]) -> Dict[str, Any]:
        assignment = {}
        for i, st in enumerate(subtasks):
            bot = self.members[i % len(self.members)] if self.members else None
            assignment[st] = getattr(bot, "name", None)
        return assignment

    def aggregate(self, results: List[Any]) -> Any:
        return results
