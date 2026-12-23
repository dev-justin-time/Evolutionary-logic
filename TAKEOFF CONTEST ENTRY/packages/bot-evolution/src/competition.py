"""Competition arena and tournament system."""

from typing import Any, Callable, Dict, List

try:
    from .agent import BaseBot
except ImportError:
    from agent import BaseBot


class Arena:
    def __init__(self):
        self.leaderboard: Dict[str, float] = {}

    def compete(self, bots: List[BaseBot], task: str, payload: Any, scorer: Callable[[Any, Any], float]) -> List[BaseBot]:
        results = []
        for bot in bots:
            try:
                out = bot.act(task, payload)
                score = scorer(out, payload)
            except Exception:
                score = 0.0
                out = None
            bot.fitness = (bot.fitness + score) / 2 if bot.fitness else score
            results.append((bot, score))
        results.sort(key=lambda x: x[1], reverse=True)
        for bot, score in results:
            self.leaderboard[bot.name] = score
        return [b for b, _ in results]

    def top(self, n: int = 5) -> List[tuple]:
        items = sorted(self.leaderboard.items(), key=lambda x: x[1], reverse=True)
        return items[:n]
