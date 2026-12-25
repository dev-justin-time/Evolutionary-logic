"""Bot memory with vector similarity search."""

import json
import math
import os
import sqlite3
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
    def __init__(self, db_path: str | None = None, max_entries: int = 1000):
        self.entries: List[Tuple[List[float], Any]] = []
        self.max_entries = max_entries
        if db_path is None:
            db_path = os.getenv("OPENTAKEOFF_DB_PATH", os.getenv("BOT_MEMORY_DB_PATH", ""))
        self.db_path = db_path or ""
        if self.db_path:
            try:
                conn = sqlite3.connect(self.db_path)
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS vectors (id INTEGER PRIMARY KEY AUTOINCREMENT, vector_json TEXT, payload_json TEXT)"
                )
                conn.commit()
                for row in conn.execute("SELECT vector_json, payload_json FROM vectors"):
                    try:
                        self.entries.append((json.loads(row[0]), json.loads(row[1])))
                    except Exception:
                        pass
                conn.close()
            except Exception:
                self.db_path = ""

    def add(self, vector: List[float], payload: Any) -> None:
        # Evict oldest entry when at capacity (FIFO).
        if len(self.entries) >= self.max_entries:
            self.entries.pop(0)
        self.entries.append((vector, payload))
        if self.db_path:
            try:
                conn = sqlite3.connect(self.db_path)
                conn.execute(
                    "INSERT INTO vectors (vector_json, payload_json) VALUES (?, ?)",
                    (json.dumps(vector), json.dumps(payload, default=str)),
                )
                conn.commit()
                conn.close()
            except Exception:
                pass

    def search(self, query: List[float], top_k: int = 5) -> List[Any]:
        try:
            scored = sorted(self.entries, key=lambda e: cosine(query, e[0]), reverse=True)
            return [e[1] for e in scored[:top_k]]
        except Exception:
            return []

    def clear(self) -> None:
        self.entries.clear()

    def compress(self, max_entries: int = 100) -> None:
        if len(self.entries) > max_entries:
            self.entries = self.entries[-max_entries:]

    def size(self) -> int:
        return len(self.entries)
