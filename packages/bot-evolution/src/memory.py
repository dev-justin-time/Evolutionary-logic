"""Bot memory with vector similarity search."""

import math
from typing import Any, List, Tuple


def cosine(a: List[float], b: List[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


class VectorMemory:
    def __init__(self):
        self.entries: List[Tuple[List[float], Any]] = []

    def add(self, vector: List[float], payload: Any) -> None:
        self.entries.append((vector, payload))

    def search(self, query: List[float], top_k: int = 5) -> List[Any]:
        scored = sorted(self.entries, key=lambda e: cosine(query, e[0]), reverse=True)
        return [e[1] for e in scored[:top_k]]

    def compress(self, max_entries: int = 100) -> None:
        if len(self.entries) > max_entries:
            self.entries = self.entries[-max_entries:]

    def size(self) -> int:
        return len(self.entries)
