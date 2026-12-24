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


def load_expert_profile(path: str) -> dict:
    """Load an expert profile YAML file into a dict."""
    try:
        import yaml
    except ImportError:
        return {}
    with open(path) as f:
        return yaml.safe_load(f) or {}


# Mapping from expert ability names (snake_case) to Rust ability catalog names.
EXPERT_TO_RUST_ABILITY = {
    "spatial_reasoning": "SpatialReasoningAbility",
    "logic_chaining": "LogicalAbility",
    "schema_validation": "LogicalAbility",
    "mathematical_analysis": "MathematicalAbility",
    "vision": "VisionAbility",
    "ocr": "OcrAbility",
    "point_cloud": "PointCloudAbility",
    "takeoff": "TakeoffAbility",
    "fallback": "FallbackAbility",
    "quantification": "QuantificationAbility",
    "estimate": "EstimateAbility",
    "clash_detection": "ClashDetectionAbility",
    "rfi": "RfiAbility",
    "report": "ReportAbility",
    "permit": "PermitAbility",
    "storage": "StorageAbility",
    "caching": "CachingAbility",
    "retrieval": "RetrievalAbility",
    "consolidation": "ConsolidationAbility",
    "confidence": "ConfidenceAbility",
    "formula_consolidation": "ConsolidationAbility",
    "feature_reuse": "RetrievalAbility",
}


def resolve_rust_abilities(stack: list) -> list:
    """Map expert ability stack names to Rust catalog ability names."""
    out = []
    for a in stack or []:
        mapped = EXPERT_TO_RUST_ABILITY.get(str(a).lower())
        if mapped:
            out.append(mapped)
    # de-duplicate preserving order
    seen = set()
    uniq = []
    for a in out:
        if a not in seen:
            seen.add(a)
            uniq.append(a)
    return uniq


def expert_from_profile(path: str) -> "BaseBot":
    """Build a BaseBot from an expert profile YAML."""
    profile = load_expert_profile(path)
    name = profile.get("name", "Expert")
    spec = profile.get("domain", "general")
    bot = BaseBot(name=name, specialization=spec)
    stack = profile.get("ability_stack", [])
    bot.genome.params["ability_stack"] = stack
    bot.genome.params["rust_ability_stack"] = resolve_rust_abilities(stack)
    bot.genome.params["resource_allocation"] = profile.get("resource_allocation", {})
    bot.genome.params["memory_access"] = profile.get("memory_access", "read")
    return bot


def load_all_experts(directory: str = "configs/experts") -> list:
    """Load all expert profiles from a directory into BaseBots."""
    import os
    bots = []
    if not os.path.isdir(directory):
        return bots
    for fn in sorted(os.listdir(directory)):
        if fn.endswith((".yaml", ".yml")):
            bots.append(expert_from_profile(os.path.join(directory, fn)))
    return bots


def rust_catalog_names() -> list:
    """Return Rust ability catalog names, using bridge if available."""
    try:
        from .rust_bridge import rust_ability_names
    except Exception:
        try:
            from rust_bridge import rust_ability_names
        except Exception:
            return []
    return rust_ability_names()


def validate_expert_stacks(directory: str = "configs/experts") -> dict:
    """Report which expert abilities are backed by the Rust catalog."""
    catalog = set(rust_catalog_names())
    result = {}
    for bot in load_all_experts(directory):
        resolved = bot.genome.params.get("rust_ability_stack", [])
        result[bot.name] = {
            "stack": bot.genome.params.get("ability_stack", []),
            "rust_backed": [a for a in resolved if a in catalog] if catalog else resolved,
            "unmapped": [a for a in (bot.genome.params.get("ability_stack") or []) if a.lower() not in EXPERT_TO_RUST_ABILITY],
        }
    return result
