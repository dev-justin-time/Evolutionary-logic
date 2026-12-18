"""Reinforcement learning: Q-learning."""

import random
from collections import defaultdict
from typing import Any, List, Tuple


class QLearningAgent:
    def __init__(self, actions: List[str], alpha: float = 0.1, gamma: float = 0.9, epsilon: float = 0.2):
        self.actions = actions
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.q: defaultdict = defaultdict(lambda: {a: 0.0 for a in actions})

    def choose_action(self, state: Any) -> str:
        if random.random() < self.epsilon:
            return random.choice(self.actions)
        qvals = self.q[state]
        return max(self.actions, key=lambda a: qvals[a])

    def update(self, state: Any, action: str, reward: float, next_state: Any, done: bool) -> None:
        q = self.q[state][action]
        target = reward
        if not done:
            target += self.gamma * max(self.q[next_state].values())
        self.q[state][action] = q + self.alpha * (target - q)

    def best_action(self, state: Any) -> str:
        return max(self.actions, key=lambda a: self.q[state][a])
