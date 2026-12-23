"""Real-time leaderboard system."""

from typing import Any, Dict, List


class Leaderboard:
    def __init__(self):
        self.boards: Dict[str, Dict[str, float]] = {}

    def update(self, board_name: str, entity: str, score: float) -> None:
        self.boards.setdefault(board_name, {})[entity] = score

    def top(self, board_name: str, n: int = 10) -> List[tuple]:
        items = sorted(self.boards.get(board_name, {}).items(), key=lambda x: x[1], reverse=True)
        return items[:n]

    def boards_list(self) -> List[str]:
        return list(self.boards.keys())

    def remove(self, board_name: str, entity: str) -> None:
        if board_name in self.boards:
            self.boards[board_name].pop(entity, None)
