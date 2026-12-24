"""Backup automation for persistent stores."""

import os
import shutil
import time
from datetime import datetime
from typing import List


class BackupManager:
    def __init__(self, backup_dir: str = "backups"):
        self.backup_dir = backup_dir
        os.makedirs(backup_dir, exist_ok=True)

    def backup_file(self, src_path: str) -> str:
        if not os.path.exists(src_path):
            return ""
        stamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        name = os.path.basename(src_path)
        dest = os.path.join(self.backup_dir, f"{name}.{stamp}.bak")
        shutil.copyfile(src_path, dest)
        return dest

    def backup_all(self, db_paths: List[str]) -> List[str]:
        out = []
        for p in db_paths:
            r = self.backup_file(p)
            if r:
                out.append(r)
        return out

    def prune_old(self, keep: int = 10) -> int:
        files = sorted(os.listdir(self.backup_dir))
        removed = 0
        if len(files) > keep:
            for f in files[: len(files) - keep]:
                try:
                    os.remove(os.path.join(self.backup_dir, f))
                    removed += 1
                except OSError:
                    pass
        return removed

    def last_backup_age(self, filename: str) -> float:
        # seconds since last backup of a given base filename
        candidates = [f for f in os.listdir(self.backup_dir) if f.startswith(filename)]
        if not candidates:
            return float("inf")
        latest = max(candidates)
        mtime = os.path.getmtime(os.path.join(self.backup_dir, latest))
        return time.time() - mtime
