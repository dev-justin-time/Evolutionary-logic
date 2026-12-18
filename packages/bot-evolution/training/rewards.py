"""Fitness functions for bot evaluation."""


def accuracy_score(predicted, expected) -> float:
    if predicted == expected:
        return 1.0
    try:
        return max(0.0, 1.0 - abs(predicted - expected) / max(1.0, abs(expected)))
    except Exception:
        return 0.0


def speed_score(elapsed_ms: float, target_ms: float = 1000.0) -> float:
    if elapsed_ms <= 0:
        return 1.0
    return min(1.0, target_ms / elapsed_ms)


def resource_score(used: float, budget: float = 1.0) -> float:
    if used <= 0:
        return 1.0
    return max(0.0, 1.0 - used / budget)


def composite(predicted, expected, elapsed_ms, used) -> float:
    return 0.5 * accuracy_score(predicted, expected) + 0.3 * speed_score(elapsed_ms) + 0.2 * resource_score(used)
