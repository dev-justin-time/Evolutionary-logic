"""Billing and paywall helpers."""

import os
import sqlite3
import time
from typing import Any, Dict, Optional


class BillingStore:
    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or os.getenv("BILLING_DB_PATH", "billing.db")
        self.conn = sqlite3.connect(self.db_path)
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS subscriptions (
                user_id TEXT PRIMARY KEY,
                plan TEXT NOT NULL,
                status TEXT NOT NULL,
                started_at REAL,
                expires_at REAL
            )"""
        )
        self.conn.commit()

    def set_plan(self, user_id: str, plan: str, days: int = 30) -> None:
        now = time.time()
        self.conn.execute(
            "INSERT OR REPLACE INTO subscriptions (user_id, plan, status, started_at, expires_at) VALUES (?,?,?,?,?)",
            (user_id, plan, "active", now, now + days * 86400),
        )
        self.conn.commit()

    def get(self, user_id: str) -> Optional[Dict[str, Any]]:
        row = self.conn.execute(
            "SELECT plan, status, started_at, expires_at FROM subscriptions WHERE user_id=?", (user_id,)
        ).fetchone()
        if not row:
            return None
        return {"user_id": user_id, "plan": row[0], "status": row[1], "started_at": row[2], "expires_at": row[3]}

    def is_active(self, user_id: str) -> bool:
        sub = self.get(user_id)
        if not sub or sub["status"] != "active":
            return False
        return sub["expires_at"] >= time.time()

    def require_feature(self, user_id: str, feature: str) -> bool:
        # free features allowed; premium features need active paid plan
        free_features = {"basic_takeoff", "view_artifacts"}
        if feature in free_features:
            return True
        return self.is_active(user_id)


class Paywall:
    def __init__(self, billing: BillingStore):
        self.billing = billing

    def gate(self, user_id: str, feature: str) -> Dict[str, Any]:
        if self.billing.require_feature(user_id, feature):
            return {"allowed": True}
        return {"allowed": False, "reason": "upgrade_required", "feature": feature}
