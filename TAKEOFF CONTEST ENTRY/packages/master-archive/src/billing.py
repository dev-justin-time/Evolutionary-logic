"""Billing and paywall helpers.

Wallet address is the user identity. Payments can be made in BASE/USDC/ETH/SOLANA/BTC.
"""

import os
import sqlite3
import time
from typing import Any, Dict, Optional

try:
    from .smart_contract import SmartContractStore, PaymentProvider, SUPPORTED_ASSETS
except Exception:
    from smart_contract import SmartContractStore, PaymentProvider, SUPPORTED_ASSETS


class BillingStore:
    def __init__(self, db_path: Optional[str] = None, nft_store=None, provider=None):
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
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                wallet TEXT NOT NULL,
                asset TEXT NOT NULL,
                amount REAL NOT NULL,
                contract_id TEXT,
                tx_hash TEXT,
                status TEXT NOT NULL,
                created_at REAL
            )"""
        )
        self.conn.commit()
        try:
            from .smart_contract import SmartContractStore, PaymentProvider
        except Exception:
            from smart_contract import SmartContractStore, PaymentProvider
        self.nft_store = nft_store or SmartContractStore()
        self.provider = provider or PaymentProvider()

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
        # free features allowed; premium features need active paid plan or NFT
        free_features = {"basic_takeoff", "view_artifacts", "basic_estimate", "basic_clash"}
        if feature in free_features:
            return True
        if self.is_active(user_id):
            return True
        return self.nft_store.active_nft_for_wallet(user_id) is not None

    def purchase(self, wallet: str, plan: str, period: str, asset: str, amount: float) -> Dict[str, Any]:
        if asset not in SUPPORTED_ASSETS:
            raise ValueError(f"unsupported asset: {asset}")
        from .smart_contract import SmartContractService
        svc = SmartContractService(store=self.nft_store, provider=self.provider)
        result = svc.purchase(wallet, plan, period, asset, amount)
        cid = result["contract_id"]
        self.conn.execute(
            "INSERT INTO payments (wallet, asset, amount, contract_id, status, created_at) VALUES (?,?,?,?,?,?)",
            (wallet, asset, float(amount), cid, "pending", time.time()),
        )
        self.conn.commit()
        return result

    def confirm_payment(self, contract_id: str, tx_hash: str) -> Dict[str, Any]:
        from .smart_contract import SmartContractService
        svc = SmartContractService(store=self.nft_store, provider=self.provider)
        result = svc.confirm_payment(contract_id, tx_hash)
        if result.get("ok"):
            self.conn.execute(
                "UPDATE payments SET tx_hash=?, status='paid' WHERE contract_id=?",
                (tx_hash, contract_id),
            )
            # also activate subscription for the period
            nft = self.nft_store.get_nft(result["token_id"])
            if nft:
                days = {"day": 1, "week": 7, "year": 365}.get(nft["period"], 30)
                self.set_plan(nft["owner_wallet"], "paid", days)
            self.conn.commit()
        return result

    def is_active(self, user_id: str) -> bool:
        sub = self.get(user_id)
        if sub and sub["status"] == "active" and sub["expires_at"] >= time.time():
            return True
        return self.nft_store.active_nft_for_wallet(user_id) is not None


class Paywall:
    def __init__(self, billing: BillingStore):
        self.billing = billing

    def gate(self, user_id: str, feature: str) -> Dict[str, Any]:
        if self.billing.require_feature(user_id, feature):
            return {"allowed": True}
        return {"allowed": False, "reason": "upgrade_required", "feature": feature}
