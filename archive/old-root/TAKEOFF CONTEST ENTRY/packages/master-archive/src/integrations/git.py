"""Git repository sync for artifacts."""

import json
import os
import subprocess
from pathlib import Path
from typing import Any, List


class GitIntegration:
    def __init__(self, repo_path: str):
        self.repo_path = repo_path

    def _run(self, *args) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["git", *args],
            cwd=self.repo_path,
            capture_output=True,
            text=True,
        )

    def sync_artifacts(self, artifacts: List[Any]) -> int:
        out_dir = Path(self.repo_path) / "artifacts"
        out_dir.mkdir(parents=True, exist_ok=True)
        count = 0
        for a in artifacts:
            data = a if isinstance(a, dict) else (a.__dict__ if hasattr(a, "__dict__") else {"value": a})
            aid = data.get("id") if isinstance(data, dict) else None
            if aid is None:
                aid = getattr(a, "id", None) or f"artifact-{count}"
            path = out_dir / f"{aid}.json"
            path.write_text(json.dumps(data, default=str, indent=2), encoding="utf-8")
            count += 1
        # stage
        self._run("add", "artifacts")
        return count

    def commit(self, message: str = "sync artifacts") -> bool:
        r = self._run("commit", "-m", message)
        return r.returncode == 0

    def export(self, artifact: Any) -> str:
        aid = getattr(artifact, "id", None)
        if aid is None and isinstance(artifact, dict):
            aid = artifact.get("id", "unknown")
        return f"exported:{aid}"

    def is_repo(self) -> bool:
        r = self._run("rev-parse", "--is-inside-work-tree")
        return r.returncode == 0
