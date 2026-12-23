"""Swarm visualization helpers."""

from typing import Any, Dict, List


class SwarmVisualizer:
    def __init__(self):
        pass

    def topology(self, agents: List[Any], links: List[tuple]) -> Dict[str, Any]:
        return {
            "nodes": [{"id": getattr(a, "name", str(a)), "role": getattr(a, "role", "")} for a in agents],
            "edges": [{"from": l[0], "to": l[1]} for l in links],
        }

    def gantt(self, assignments: Dict[str, str]) -> List[Dict[str, Any]]:
        return [{"task": k, "bot": v} for k, v in assignments.items()]

    def message_flow(self, messages: List[Any]) -> List[Dict[str, Any]]:
        return [{"from": getattr(m, "sender", ""), "to": getattr(m, "receiver", ""), "type": getattr(m, "msg_type", "")} for m in messages]
