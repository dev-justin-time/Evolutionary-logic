"""Base agent with role and communication."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Message:
    sender: str
    receiver: str
    msg_type: str
    payload: Any
    timestamp: float = 0.0
    priority: int = 0


class BaseAgent:
    def __init__(self, name: str, role: str = "specialist"):
        self.name = name
        self.role = role
        self.inbox: List[Message] = []
        self.outbox: List[Message] = []

    def send(self, receiver: str, msg_type: str, payload: Any, priority: int = 0) -> Message:
        m = Message(self.name, receiver, msg_type, payload, priority=priority)
        self.outbox.append(m)
        return m

    def receive(self, message: Message) -> None:
        self.inbox.append(message)

    def switch_role(self, new_role: str) -> None:
        self.role = new_role

    def pending_messages(self) -> List[Message]:
        return list(self.inbox)
