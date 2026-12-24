"""RL for continuous improvement."""

import random
from collections import defaultdict
from typing import Any, List


class RLAgent:
    def __init__(self, actions: List[str], alpha: float = 0.1, gamma: float = 0.9, epsilon: float = 0.2):
        self.actions = actions
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.q = defaultdict(lambda: {a: 0.0 for a in actions})

    def choose(self, state: Any) -> str:
        if random.random() < self.epsilon:
            return random.choice(self.actions)
        return max(self.actions, key=lambda a: self.q[state][a])

    def update(self, state: Any, action: str, reward: float, next_state: Any, done: bool) -> None:
        q = self.q[state][action]
        target = reward + (0 if done else self.gamma * max(self.q[next_state].values()))
        self.q[state][action] = q + self.alpha * (target - q)

    def transfer(self, other: "RLAgent") -> None:
        for s, vals in other.q.items():
            self.q[s] = dict(vals)
