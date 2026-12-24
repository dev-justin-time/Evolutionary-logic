"""Smart contract and NFT license issuance for paid features.

Payment flow:
1. Buyer (wallet) requests a plan for a period (day/week/year).
2. A smart contract record is created with a pending status.
3. Buyer pays in one of: BASE, USDC, ETH, SOLANA, BTC.
4. On confirmed payment, an NFT license is minted to the buyer wallet.
5. The NFT grants paid features for the chosen period.

Wallet address is the user identity.
"""

import hashlib
import json
import os
import sqlite3
import time
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

SUPPORTED_ASSETS = {"BASE", "USDC", "ETH", "SOLANA", "BTC"}
PERIODS = {"day": 1, "week": 7, "year": 365}

PAID_FEATURES = {
    "persistent_storage",
    "multi_user",
    "advanced_formulas",
    "spatial_rendering",
    "gui_pages",
    "swarm_coordination",
    "gpu_optimization",
    "feedback_automation",
    "analytics_dashboards",
    "external_bim",
}


def _period_days(period: str) -> int:
    if period not in PERIODS:
        raise ValueError(f"unsupported period: {period}")
    return PERIODS[period]


class SmartContractStore:
    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or os.getenv("SMART_CONTRACT_DB_PATH", "smart_contracts.db")
        self._init_schema()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def _init_schema(self) -> None:
        conn = self._connect()
        try:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS contracts (
                    id TEXT PRIMARY KEY,
                    buyer_wallet TEXT NOT NULL,
                    plan TEXT NOT NULL,
                    period TEXT NOT NULL,
                    asset TEXT NOT NULL,
                    amount REAL NOT NULL,
                    status TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    tx_hash TEXT,
                    paid_at REAL
                );
                CREATE TABLE IF NOT EXISTS nfts (
                    token_id TEXT PRIMARY KEY,
                    contract_id TEXT NOT NULL,
                    owner_wallet TEXT NOT NULL,
                    issued_at REAL NOT NULL,
                    expires_at REAL NOT NULL,
                    period TEXT NOT NULL,
                    asset TEXT NOT NULL,
                    tx_hash TEXT,
                    revoked INTEGER DEFAULT 0,
                    FOREIGN KEY (contract_id) REFERENCES contracts(id)
                );
                """
            )
            conn.commit()
        finally:
            conn.close()

    # ---- contracts ----
    def create_contract(self, buyer_wallet: str, plan: str, period: str, asset: str, amount: float) -> str:
        if asset not in SUPPORTED_ASSETS:
            raise ValueError(f"unsupported asset: {asset}")
        _period_days(period)
        cid = str(uuid.uuid4())
        conn = self._connect()
        try:
            conn.execute(
                "INSERT INTO contracts (id, buyer_wallet, plan, period, asset, amount, status, created_at) VALUES (?,?,?,?,?,?,?,?)",
                (cid, buyer_wallet, plan, period, asset, float(amount), "pending", time.time()),
            )
            conn.commit()
        finally:
            conn.close()
        return cid

    def get_contract(self, contract_id: str) -> Optional[Dict[str, Any]]:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT id, buyer_wallet, plan, period, asset, amount, status, created_at, tx_hash, paid_at FROM contracts WHERE id=?",
                (contract_id,),
            ).fetchone()
        finally:
            conn.close()
        if not row:
            return None
        return {
            "id": row[0],
            "buyer_wallet": row[1],
            "plan": row[2],
            "period": row[3],
            "asset": row[4],
            "amount": row[5],
            "status": row[6],
            "created_at": row[7],
            "tx_hash": row[8],
            "paid_at": row[9],
        }

    def mark_paid(self, contract_id: str, tx_hash: str) -> bool:
        conn = self._connect()
        try:
            cur = conn.execute(
                "UPDATE contracts SET status='paid', tx_hash=?, paid_at=? WHERE id=? AND status='pending'",
                (tx_hash, time.time(), contract_id),
            )
            conn.commit()
            ok = cur.rowcount > 0
        finally:
            conn.close()
        return ok

    # ---- nfts ----
    def mint_nft(self, contract_id: str) -> Optional[str]:
        c = self.get_contract(contract_id)
        if not c or c["status"] != "paid":
            return None
        # idempotent: one NFT per contract
        existing = self.nft_for_contract(contract_id)
        if existing:
            return existing["token_id"]
        token_id = "nft-" + hashlib.sha256(contract_id.encode()).hexdigest()[:16]
        issued = time.time()
        expires = issued + _period_days(c["period"]) * 86400
        conn = self._connect()
        try:
            conn.execute(
                "INSERT INTO nfts (token_id, contract_id, owner_wallet, issued_at, expires_at, period, asset, tx_hash) VALUES (?,?,?,?,?,?,?,?)",
                (token_id, contract_id, c["buyer_wallet"], issued, expires, c["period"], c["asset"], c["tx_hash"]),
            )
            conn.commit()
        finally:
            conn.close()
        return token_id

    def nft_for_contract(self, contract_id: str) -> Optional[Dict[str, Any]]:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT token_id, contract_id, owner_wallet, issued_at, expires_at, period, asset, tx_hash, revoked FROM nfts WHERE contract_id=?",
                (contract_id,),
            ).fetchone()
        finally:
            conn.close()
        if not row:
            return None
        return self._nft_row(row)

    def get_nft(self, token_id: str) -> Optional[Dict[str, Any]]:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT token_id, contract_id, owner_wallet, issued_at, expires_at, period, asset, tx_hash, revoked FROM nfts WHERE token_id=?",
                (token_id,),
            ).fetchone()
        finally:
            conn.close()
        if not row:
            return None
        return self._nft_row(row)

    def _nft_row(self, row) -> Dict[str, Any]:
        return {
            "token_id": row[0],
            "contract_id": row[1],
            "owner_wallet": row[2],
            "issued_at": row[3],
            "expires_at": row[4],
            "period": row[5],
            "asset": row[6],
            "tx_hash": row[7],
            "revoked": bool(row[8]),
        }

    def active_nft_for_wallet(self, wallet: str, now: Optional[float] = None) -> Optional[Dict[str, Any]]:
        now = now or time.time()
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT token_id, contract_id, owner_wallet, issued_at, expires_at, period, asset, tx_hash, revoked FROM nfts WHERE owner_wallet=? AND revoked=0",
                (wallet,),
            ).fetchall()
        finally:
            conn.close()
        for row in rows:
            nft = self._nft_row(row)
            if nft["expires_at"] >= now:
                return nft
        return None

    def revoke_nft(self, token_id: str) -> bool:
        conn = self._connect()
        try:
            cur = conn.execute("UPDATE nfts SET revoked=1 WHERE token_id=?", (token_id,))
            conn.commit()
            return cur.rowcount > 0
        finally:
            conn.close()

    def list_nfts(self, wallet: Optional[str] = None) -> List[Dict[str, Any]]:
        conn = self._connect()
        try:
            if wallet:
                rows = conn.execute(
                    "SELECT token_id, contract_id, owner_wallet, issued_at, expires_at, period, asset, tx_hash, revoked FROM nfts WHERE owner_wallet=?",
                    (wallet,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT token_id, contract_id, owner_wallet, issued_at, expires_at, period, asset, tx_hash, revoked FROM nfts"
                ).fetchall()
        finally:
            conn.close()
        return [self._nft_row(r) for r in rows]


class PaymentProvider:
    """Thin payment provider integration (Stripe/Coinbase-style)."""

    def __init__(self, provider: str = "mock", secret: Optional[str] = None):
        self.provider = provider
        self.secret = secret or os.getenv("PAYMENT_PROVIDER_SECRET", "dev-secret")

    def create_intent(self, amount: float, asset: str, wallet: str, contract_id: str) -> Dict[str, Any]:
        # Production: call provider API. Here we return a deterministic mock intent.
        intent_id = "pi-" + hashlib.sha256(f"{contract_id}:{amount}:{asset}".encode()).hexdigest()[:12]
        return {
            "provider": self.provider,
            "intent_id": intent_id,
            "amount": amount,
            "asset": asset,
            "wallet": wallet,
            "contract_id": contract_id,
            "checkout_url": f"https://pay.example.com/checkout/{intent_id}",
            "status": "requires_payment",
        }

    def verify_webhook(self, payload: bytes, signature: str) -> bool:
        import hmac
        expected = hmac.new(self.secret.encode(), payload, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature or "")

    def parse_webhook(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        # Expected payload: {contract_id, tx_hash, amount, asset, status}
        return {
            "contract_id": payload.get("contract_id"),
            "tx_hash": payload.get("tx_hash"),
            "amount": payload.get("amount"),
            "asset": payload.get("asset"),
            "status": payload.get("status", "succeeded"),
        }


class SmartContractService:
    def __init__(self, store: Optional[SmartContractStore] = None, provider: Optional[PaymentProvider] = None):
        self.store = store or SmartContractStore()
        self.provider = provider or PaymentProvider()

    def purchase(self, buyer_wallet: str, plan: str, period: str, asset: str, amount: float) -> Dict[str, Any]:
        cid = self.store.create_contract(buyer_wallet, plan, period, asset, amount)
        intent = self.provider.create_intent(amount, asset, buyer_wallet, cid)
        return {"contract_id": cid, "payment_intent": intent}

    def confirm_payment(self, contract_id: str, tx_hash: str) -> Dict[str, Any]:
        ok = self.store.mark_paid(contract_id, tx_hash)
        if not ok:
            return {"ok": False, "reason": "contract_not_pending"}
        token_id = self.store.mint_nft(contract_id)
        return {"ok": True, "token_id": token_id}

    def handle_webhook(self, payload: Dict[str, Any], signature: Optional[str] = None, raw: Optional[bytes] = None) -> Dict[str, Any]:
        if raw is not None and signature is not None:
            if not self.provider.verify_webhook(raw, signature):
                return {"ok": False, "reason": "bad_signature"}
        parsed = self.provider.parse_webhook(payload)
        if parsed.get("status") != "succeeded":
            return {"ok": False, "reason": "payment_not_succeeded"}
        cid = parsed["contract_id"]
        tx = parsed["tx_hash"]
        if not cid or not tx:
            return {"ok": False, "reason": "missing_fields"}
        return self.confirm_payment(cid, tx)

    def license_for_wallet(self, wallet: str) -> Optional[Dict[str, Any]]:
        return self.store.active_nft_for_wallet(wallet)

    def has_paid_access(self, wallet: str, now: Optional[float] = None) -> bool:
        return self.store.active_nft_for_wallet(wallet, now) is not None
