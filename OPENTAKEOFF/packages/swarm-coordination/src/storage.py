"""Persistent storage helper for swarm-coordination (SQLite)."""

import os
import sqlite3
import json
from pathlib import Path


class SwarmStorage:
    def __init__(self, db_path: str = None):
        self.db_path = Path(db_path or os.getenv("OPENTAKEOFF_DB_PATH", "opentakeoff.db"))
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.execute("CREATE TABLE IF NOT EXISTS kv (k TEXT PRIMARY KEY, v TEXT)")
        self.conn.commit()

    def set(self, key: str, value):
        self.conn.execute("INSERT OR REPLACE INTO kv(k,v) VALUES(?,?)", (key, json.dumps(value)))
        self.conn.commit()

    def get(self, key: str, default=None):
        cur = self.conn.execute("SELECT v FROM kv WHERE k=?", (key,))
        row = cur.fetchone()
        if not row:
            return default
        try:
            return json.loads(row[0])
        except Exception:
            return row[0]

    def all(self):
        cur = self.conn.execute("SELECT k,v FROM kv")
        out = {}
        for k, v in cur.fetchall():
            try:
                out[k] = json.loads(v)
            except Exception:
                out[k] = v
        return out