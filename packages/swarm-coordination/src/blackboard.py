"""Shared blackboard with CRDT-style synchronization."""

from typing import Any, Dict, Set


class Blackboard:
    def __init__(self):
        self.data: Dict[str, Any] = {}
        self.subscribers: Dict[str, Set[str]] = {}
        self.version: int = 0

    def post(self, topic: str, value: Any) -> None:
        self.data[topic] = value
        self.version += 1

    def read(self, topic: str) -> Any:
        return self.data.get(topic)

    def subscribe(self, agent_name: str, topic: str) -> None:
        self.subscribers.setdefault(topic, set()).add(agent_name)

    def notify(self, topic: str) -> List[str]:
        return list(self.subscribers.get(topic, set()))

    def topics(self) -> List[str]:
        return list(self.data.keys())

    def sync(self, other: "Blackboard") -> None:
        for k, v in other.data.items():
            if k not in self.data:
                self.data[k] = v
        self.version = max(self.version, other.version)
