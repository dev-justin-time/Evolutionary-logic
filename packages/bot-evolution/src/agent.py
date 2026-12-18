"""Base bot agent with genome and memory."""

import random
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List


@dataclass
class Genome:
    learning_rate: float = 0.01
    model_depth: int = 3
    strategy_weights: Dict[str, float] = field(default_factory=dict)
    params: Dict[str, Any] = field(default_factory=dict)

    def mutate(self, rate: float = 0.1) -> "Genome":
        g = Genome(
            learning_rate=self.learning_rate * (1 + random.uniform(-rate, rate)),
            model_depth=max(1, self.model_depth + random.choice([-1, 0, 1])),
            strategy_weights={k: v * (1 + random.uniform(-rate, rate)) for k, v in self.strategy_weights.items()},
            params=dict(self.params),
        )
        return g

    def crossover(self, other: "Genome") -> "Genome":
        return Genome(
            learning_rate=(self.learning_rate + other.learning_rate) / 2,
            model_depth=random.choice([self.model_depth, other.model_depth]),
            strategy_weights={k: (self.strategy_weights.get(k, 0) + other.strategy_weights.get(k, 0)) / 2 for k in set(self.strategy_weights) | set(other.strategy_weights)},
            params=dict(self.params),
        )


@dataclass
class Experience:
    task: str
    inputs: Any
    outputs: Any
    reward: float
    success: bool


class BaseBot:
    def __init__(self, name: str, specialization: str, genome: Genome | None = None):
        self.name = name
        self.specialization = specialization
        self.genome = genome or Genome()
        self.memory: List[Experience] = []
        self.fitness: float = 0.0
        self.alive: bool = True

    def act(self, task: str, payload: Any) -> Any:
        raise NotImplementedError

    def train(self, experiences: List[Experience]) -> None:
        self.memory.extend(experiences)
        if self.memory:
            self.fitness = sum(e.reward for e in self.memory) / len(self.memory)

    def mutate(self) -> "BaseBot":
        child = self.__class__(self.name + "_mut", self.specialization, self.genome.mutate())
        child.memory = list(self.memory)
        return child

    def crossover_with(self, other: "BaseBot") -> "BaseBot":
        child = self.__class__(self.name + "_cross", self.specialization, self.genome.crossover(other.genome))
        child.memory = self.memory[-5:] + other.memory[-5:]
        return child

    def retire(self) -> None:
        self.alive = False

    def score(self) -> float:
        return self.fitness
