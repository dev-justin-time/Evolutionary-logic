import concurrent.futures
import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "packages", "master-archive", "src"))

from models import PersistentArchive, Artifact
from api.rest import RestAPI


def _make_tracker():
    d = tempfile.mkdtemp()
    pa = PersistentArchive(db_path=os.path.join(d, "a.db"))
    # minimal tracker wrapper
    class T:
        def __init__(self, pa):
            self.pa = pa
        def list_all(self):
            return []
        def get(self, aid):
            return None
        def create(self, art):
            self.pa.store_artifact(art)
        def delete(self, aid):
            return self.pa.delete_artifact(aid)
    return T(pa)


def test_concurrent_health():
    tracker = _make_tracker()
    api = RestAPI(tracker, rate_limit=10000)
    token = api.auth.issue("u", "user")
    def worker(i):
        return api.health()
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as ex:
        results = list(ex.map(worker, range(100)))
    assert all(r["status"] == "ok" for r in results)


def test_concurrent_rate_limit():
    tracker = _make_tracker()
    api = RestAPI(tracker, rate_limit=5)
    token = api.auth.issue("u", "user")
    ok = 0
    blocked = 0
    for _ in range(10):
        try:
            api.list_artifacts(token=token)
            ok += 1
        except PermissionError:
            blocked += 1
    assert ok <= 5
    assert blocked >= 5
