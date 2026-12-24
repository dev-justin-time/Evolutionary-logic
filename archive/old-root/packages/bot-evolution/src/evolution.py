"""Genetic algorithm engine for bot improvement."""

import random
from typing import List, Type

try:
    from .agent import BaseBot
except ImportError:
    from agent import BaseBot


class GeneticEngine:
    def __init__(self, population_size: int = 20, elite_fraction: float = 0.2, mutation_rate: float = 0.1):
        self.population_size = population_size
        self.elite_fraction = elite_fraction
        self.mutation_rate = mutation_rate

    def select_elite(self, population: List[BaseBot]) -> List[BaseBot]:
        ranked = sorted(population, key=lambda b: b.score(), reverse=True)
        n = max(1, int(len(ranked) * self.elite_fraction))
        return ranked[:n]

    def crossover_population(self, elite: List[BaseBot]) -> List[BaseBot]:
        children = []
        while len(children) + len(elite) < self.population_size:
            a, b = random.sample(elite, 2) if len(elite) >= 2 else (elite[0], elite[0])
            children.append(a.crossover_with(b))
        return elite + children

    def mutate_population(self, population: List[BaseBot]) -> List[BaseBot]:
        out = []
        for bot in population:
            if random.random() < self.mutation_rate:
                out.append(bot.mutate())
            else:
                out.append(bot)
        return out

    def step(self, population: List[BaseBot]) -> List[BaseBot]:
        elite = self.select_elite(population)
        pop = self.crossover_population(elite)
        pop = self.mutate_population(pop)
        # retire low performers
        for bot in pop:
            if bot.score() < 0.1:
                bot.retire()
        return pop[: self.population_size]

    def run(self, population: List[BaseBot], generations: int) -> List[BaseBot]:
        for _ in range(generations):
            population = self.step(population)
        return population
