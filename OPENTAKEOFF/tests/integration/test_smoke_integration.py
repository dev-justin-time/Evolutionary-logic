"""Lightweight integration smoke test (gap.md Phase 3.1)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "packages" / "master-archive" / "src"))


def test_persistent_archive_roundtrip(tmp_path):
    from storage import PersistentArchive

    db = tmp_path / "archive.db"
    pa = PersistentArchive(db_path=str(db))
    artifact = {"id": "a1", "type": "takeoff", "creator": "test", "rating": 4.2}
    pa.store_artifact(artifact)
    got = pa.get_artifact("a1")
    assert got is not None
    assert got["id"] == "a1"
    assert got["type"] == "takeoff"