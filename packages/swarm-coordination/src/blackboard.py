"""Shared blackboard with CRDT-style synchronization."""

import json
import os
import sqlite3
from typing import Any, Dict, List, Set


class Blackboard:
    def __init__(self, db_path: str | None = None):
        self.data: Dict[str, Any] = {}
        self.subscribers: Dict[str, Set[str]] = {}
        self.version: int = 0
        if db_path is None:
            db_path = os.getenv("OPENTAKEOFF_DB_PATH", os.getenv("SWARM_BLACKBOARD_DB_PATH", ""))
        self.db_path = db_path or ""
        if self.db_path:
            try:
                conn = sqlite3.connect(self.db_path)
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS blackboard (topic TEXT PRIMARY KEY, value_json TEXT, version INTEGER)"
                )
                conn.commit()
                for topic, value_json, version in conn.execute(
                    "SELECT topic, value_json, version FROM blackboard"
                ):
                    try:
                        self.data[topic] = json.loads(value_json)
                    except Exception:
                        self.data[topic] = value_json
                    self.version = max(self.version, version or 0)
                conn.close()
            except Exception:
                self.db_path = ""

    def _persist(self, topic: str) -> None:
        if not self.db_path:
            return
        try:
            conn = sqlite3.connect(self.db_path)
            conn.execute(
                "INSERT OR REPLACE INTO blackboard (topic, value_json, version) VALUES (?, ?, ?)",
                (topic, json.dumps(self.data.get(topic), default=str), self.version),
            )
            conn.commit()
            conn.close()
        except Exception:
            pass

    def post(self, topic: str, value: Any) -> None:
        self.data[topic] = value
        self.version += 1
        self._persist(topic)

    def read(self, topic: str) -> Any:
        return self.data.get(topic)

    def subscribe(self, agent_name: str, topic: str) -> None:
        self.subscribers.setdefault(topic, set()).add(agent_name)

    def notify(self, topic: str) -> List[str]:
        return list(self.subscribers.get(topic, set()))

    def topics(self) -> List[str]:
        return list(self.data.keys())

    def sync(self, other: "Blackboard") -> None:
        for k, v in other.data.items():
            if k not in self.data:
                self.data[k] = v
                self._persist(k)
        self.version = max(self.version, other.version)
