"""Topic tagging and search."""

from typing import Any, Dict, List


class Indexer:
    def __init__(self):
        self.artifacts: Dict[str, Any] = {}
        self.tags: Dict[str, List[str]] = {}

    def index(self, artifact_id: str, content: str, tags: List[str]) -> None:
        self.artifacts[artifact_id] = content
        self.tags[artifact_id] = tags

    def _tokenize(self, text: str) -> List[str]:
        import re
        return [w for w in re.findall(r"[a-zA-Z0-9_]+", str(text).lower()) if len(w) > 1]

    def _idf(self) -> Dict[str, float]:
        import math
        n = len(self.artifacts) or 1
        df: Dict[str, int] = {}
        for content in self.artifacts.values():
            for w in set(self._tokenize(content)):
                df[w] = df.get(w, 0) + 1
        return {w: math.log((n + 1) / (c + 1)) + 1.0 for w, c in df.items()}

    def _vec(self, tokens: List[str], idf: Dict[str, float]) -> Dict[str, float]:
        tf: Dict[str, int] = {}
        for w in tokens:
            tf[w] = tf.get(w, 0) + 1
        return {w: (c / max(len(tokens), 1)) * idf.get(w, 1.0) for w, c in tf.items()}

    def _cosine(self, a: Dict[str, float], b: Dict[str, float]) -> float:
        import math
        keys = set(a) | set(b)
        dot = sum(a.get(k, 0.0) * b.get(k, 0.0) for k in keys)
        na = math.sqrt(sum(v * v for v in a.values()))
        nb = math.sqrt(sum(v * v for v in b.values()))
        if na == 0 or nb == 0:
            return 0.0
        return dot / (na * nb)

    def search_text(self, query: str) -> List[str]:
        q = query.lower()
        return [aid for aid, content in self.artifacts.items() if q in str(content).lower()]

    def search_tags(self, tag: str) -> List[str]:
        return [aid for aid, tags in self.tags.items() if tag in tags]

    def semantic_search(self, query: str) -> List[str]:
        if not self.artifacts:
            return []
        idf = self._idf()
        qvec = self._vec(self._tokenize(query), idf)
        scored = []
        for aid, content in self.artifacts.items():
            cvec = self._vec(self._tokenize(content), idf)
            scored.append((aid, self._cosine(qvec, cvec)))
        scored.sort(key=lambda x: x[1], reverse=True)
        return [aid for aid, s in scored if s > 0]

    def taxonomy(self) -> Dict[str, List[str]]:
        tree: Dict[str, List[str]] = {}
        for aid, tags in self.tags.items():
            for t in tags:
                tree.setdefault(t, []).append(aid)
        return tree
