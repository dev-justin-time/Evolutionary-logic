"""Data migration script for persistence stores.

Usage:
    python tools/migrate_persistence.py --src old.db --dst new.db
"""

import argparse
import os
import sqlite3
import shutil


def migrate(src: str, dst: str) -> None:
    if not os.path.exists(src):
        raise FileNotFoundError(src)
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True) if os.path.dirname(dst) else None
    shutil.copyfile(src, dst)
    # ensure new tables exist
    conn = sqlite3.connect(dst)
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS subscriptions (
                user_id TEXT PRIMARY KEY, plan TEXT NOT NULL, status TEXT NOT NULL,
                started_at REAL, expires_at REAL
            );
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT, wallet TEXT NOT NULL, asset TEXT NOT NULL,
                amount REAL NOT NULL, contract_id TEXT, tx_hash TEXT, status TEXT NOT NULL, created_at REAL
            );
            CREATE TABLE IF NOT EXISTS contracts (
                id TEXT PRIMARY KEY, buyer_wallet TEXT NOT NULL, plan TEXT NOT NULL, period TEXT NOT NULL,
                asset TEXT NOT NULL, amount REAL NOT NULL, status TEXT NOT NULL, created_at REAL NOT NULL,
                tx_hash TEXT, paid_at REAL
            );
            CREATE TABLE IF NOT EXISTS nfts (
                token_id TEXT PRIMARY KEY, contract_id TEXT NOT NULL, owner_wallet TEXT NOT NULL,
                issued_at REAL NOT NULL, expires_at REAL NOT NULL, period TEXT NOT NULL, asset TEXT NOT NULL,
                tx_hash TEXT, revoked INTEGER DEFAULT 0
            );
            """
        )
        conn.commit()
    finally:
        conn.close()
    print(f"migrated {src} -> {dst}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--dst", required=True)
    args = ap.parse_args()
    migrate(args.src, args.dst)


if __name__ == "__main__":
    main()
