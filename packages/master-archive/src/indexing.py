"""Topic tagging and search."""

from typing import Any, Dict, List


class Indexer:
    def __init__(self):
        self.artifacts: Dict[str, Any] = {}
        self.tags: Dict[str, List[str]] = {}

    def index(self, artifact_id: str, content: str, tags: List[str]) -> None:
        self.artifacts[artifact_id] = content
        self.tags[artifact_id] = tags

    def search_text(self, query: str) -> List[str]:
        q = query.lower()
        return [aid for aid, content in self.artifacts.items() if q in str(content).lower()]

    def search_tags(self, tag: str) -> List[str]:
        return [aid for aid, tags in self.tags.items() if tag in tags]

    def semantic_search(self, query: str) -> List[str]:
        # placeholder: same as text search
        return self.search_text(query)

    def taxonomy(self) -> Dict[str, List[str]]:
        tree: Dict[str, List[str]] = {}
        for aid, tags in self.tags.items():
            for t in tags:
                tree.setdefault(t, []).append(aid)
        return tree
