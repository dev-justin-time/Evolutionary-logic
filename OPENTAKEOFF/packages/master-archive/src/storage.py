"""Persistent storage for master-archive.

Gap.md Phase 1.1 asks for a dedicated storage module. The PersistentArchive
implementation lives in models.py; this module re-exports it so callers can
import from either location without duplicating logic.
"""

try:
    from .models import PersistentArchive
except Exception:
    from models import PersistentArchive

__all__ = ["PersistentArchive"]