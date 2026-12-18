"""Peer-to-peer message passing."""

from typing import Any, Dict, List

try:
    from .agent import Message
except ImportError:
    from agent import Message


class Network:
    def __init__(self):
        self.agents: Dict[str, Any] = {}
        self.message_log: List[Message] = []

    def register(self, agent) -> None:
        self.agents[agent.name] = agent

    def route(self, message: Message) -> bool:
        target = self.agents.get(message.receiver)
        if target is None:
            return False
        # priority: critical messages first; here just deliver
        target.receive(message)
        self.message_log.append(message)
        return True

    def broadcast(self, sender: str, msg_type: str, payload: Any) -> int:
        count = 0
        for name, agent in self.agents.items():
            if name == sender:
                continue
            msg = Message(sender, name, msg_type, payload)
            agent.receive(msg)
            self.message_log.append(msg)
            count += 1
        return count

    def pending_for(self, name: str) -> List[Message]:
        agent = self.agents.get(name)
        return list(agent.inbox) if agent else []
