"""Continuous learning from user corrections."""

from typing import Any, List


class ContinuousLearner:
    def __init__(self):
        self.corrections: List[dict] = []
        self.patterns: List[str] = []

    def record_correction(self, original: Any, corrected: Any, context: Any = None) -> None:
        self.corrections.append({"original": original, "corrected": corrected, "context": context})

    def analyze(self) -> List[str]:
        # detect repeated corrections
        from collections import Counter
        keys = [str(c["original"]) for c in self.corrections]
        counts = Counter(keys)
        self.patterns = [k for k, v in counts.items() if v > 1]
        return self.patterns

    def update_training_data(self) -> List[dict]:
        return self.corrections
