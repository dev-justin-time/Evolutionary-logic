"""Swarm simulation framework."""

import random
from typing import Any, Dict, List


class SwarmSimulator:
    def __init__(self, network):
        self.network = network

    def run(self, agents: List[Any], tasks: List[str], rounds: int = 5) -> Dict[str, Any]:
        for a in agents:
            self.network.register(a)
        results = []
        for _ in range(rounds):
            for task in tasks:
                self.network.broadcast(agents[0].name if agents else "system", "task", task)
            results.append({"round_done": True})
        return {"rounds": rounds, "agents": len(agents), "results": results}

    def measure(self, start_time: float, end_time: float) -> float:
        return end_time - start_time
