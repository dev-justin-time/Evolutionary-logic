"""Artifact data models."""

import json
import os
import sqlite3
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime


class PersistentArchive:
    """SQLite-backed persistent artifact store."""

    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = os.getenv("OPENTAKEOFF_DB_PATH", "archive.db")
        self.db_path = str(db_path)
        self._init_schema()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def _init_schema(self) -> None:
        conn = self._connect()
        try:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS artifacts (
                    id TEXT PRIMARY KEY,
                    type TEXT NOT NULL,
                    creator TEXT,
                    created_at TEXT,
                    metadata_json TEXT,
                    performance_json TEXT,
                    rating REAL DEFAULT 0.0,
                    usage_count INTEGER DEFAULT 0,
                    version TEXT DEFAULT '1.0.0',
                    lineage_parent TEXT,
                    tags_json TEXT
                );
                CREATE TABLE IF NOT EXISTS ratings_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    artifact_id TEXT,
                    rating REAL,
                    rated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    rated_by TEXT,
                    FOREIGN KEY (artifact_id) REFERENCES artifacts(id)
                );
                """
            )
            conn.commit()
        finally:
            conn.close()

    def store_artifact(self, artifact: Any) -> None:
        data = artifact if isinstance(artifact, dict) else asdict(artifact)
        conn = self._connect()
        try:
            conn.execute(
                """
                INSERT OR REPLACE INTO artifacts
                (id, type, creator, created_at, metadata_json, performance_json, rating, usage_count, version, lineage_parent, tags_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data.get("id"),
                    data.get("artifact_type") or data.get("type"),
                    data.get("creator"),
                    data.get("created_at"),
                    json.dumps(data.get("metadata", {}) or data.get("task_context", {})),
                    json.dumps(data.get("performance", {})),
                    float(data.get("rating", 0.0)),
                    int(data.get("usage_count", 0)),
                    str(data.get("version", "1.0.0")),
                    data.get("lineage_parent"),
                    json.dumps(data.get("tags", [])),
                ),
            )
            conn.commit()
        finally:
            conn.close()

    def get_artifact(self, artifact_id: str) -> Optional[Dict[str, Any]]:
        conn = self._connect()
        try:
            cursor = conn.execute("SELECT * FROM artifacts WHERE id = ?", (artifact_id,))
            row = cursor.fetchone()
            if not row:
                return None
            return {
                "id": row[0],
                "type": row[1],
                "creator": row[2],
                "created_at": row[3],
                "metadata": json.loads(row[4] or "{}"),
                "performance": json.loads(row[5] or "{}"),
                "rating": row[6],
                "usage_count": row[7],
                "version": row[8],
                "lineage_parent": row[9],
                "tags": json.loads(row[10] or "[]"),
            }
        finally:
            conn.close()

    def list_artifacts(self) -> List[Dict[str, Any]]:
        conn = self._connect()
        try:
            cursor = conn.execute("SELECT id FROM artifacts")
            ids = [r[0] for r in cursor.fetchall()]
        finally:
            conn.close()
        return [self.get_artifact(i) for i in ids]

    def backup(self, dest_path: str) -> bool:
        import shutil
        try:
            shutil.copyfile(self.db_path, dest_path)
            return True
        except Exception:
            return False

    def delete_artifact(self, artifact_id: str) -> bool:
        conn = self._connect()
        try:
            cur = conn.execute("DELETE FROM artifacts WHERE id = ?", (artifact_id,))
            conn.commit()
            return cur.rowcount > 0
        finally:
            conn.close()


@dataclass
class Artifact:
    id: str
    artifact_type: str
    name: str
    creator: str
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    task_context: str = ""
    performance: Dict[str, float] = field(default_factory=dict)
    usage_count: int = 0
    rating: float = 0.0
    version: int = 1
    tags: List[str] = field(default_factory=list)
    visibility: str = "public"
    lineage: List[str] = field(default_factory=list)
    history: List[Dict[str, Any]] = field(default_factory=list)
    cross_references: List[str] = field(default_factory=list)
