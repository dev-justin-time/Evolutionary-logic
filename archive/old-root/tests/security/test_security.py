import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "packages", "master-archive", "src"))

from api.rest import RestAPI


class T:
    def list_all(self): return []
    def get(self, aid): return None
    def create(self, art): return None
    def delete(self, aid): return True


def test_auth_required():
    api = RestAPI(T())
    try:
        api.list_artifacts()
        assert False, "expected PermissionError"
    except PermissionError:
        pass


def test_invalid_token():
    api = RestAPI(T())
    try:
        api.list_artifacts(token="bad.token.here")
        assert False, "expected PermissionError"
    except PermissionError:
        pass


def test_admin_required_for_create():
    api = RestAPI(T())
    token = api.auth.issue("u", "user")
    try:
        api.create_artifact({"id": "x", "type": "t", "name": "n"}, token=token)
        assert False, "expected PermissionError"
    except PermissionError:
        pass


def test_no_hardcoded_secrets():
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    # scan python files for obvious hardcoded secret assignments
    result = subprocess.run(
        ["grep", "-R", "SECRET_KEY.*=.*['\"]", "--include=*.py", root],
        capture_output=True, text=True,
    )
    # allow env-based; flag only lines with literal strings not getenv
    bad = []
    for line in result.stdout.splitlines():
        if "getenv" in line or "os.environ" in line:
            continue
        bad.append(line)
    assert not bad, f"hardcoded secrets found: {bad}"
