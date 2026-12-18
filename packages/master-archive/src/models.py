"""Artifact data models."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from datetime import datetime


@dataclass
class Artifact:
    id: str
    artifact_type: str
    name: str
    creator: str
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    task_context: str = ""
    performance: Dict[str, float] = field(default_factory=dict)
    usage_count: int = 0
    rating: float = 0.0
    version: int = 1
    tags: List[str] = field(default_factory=list)
    visibility: str = "public"
    lineage: List[str] = field(default_factory=list)
    history: List[Dict[str, Any]] = field(default_factory=list)
    cross_references: List[str] = field(default_factory=list)
