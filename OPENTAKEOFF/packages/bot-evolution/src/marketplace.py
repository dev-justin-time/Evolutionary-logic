"""Bot marketplace and subscription system."""

from typing import Dict, List


class Marketplace:
    def __init__(self):
        self.listings: Dict[str, Any] = {}
        self.subscriptions: Dict[str, List[str]] = {}

    def publish(self, bot_name: str, metadata: dict) -> None:
        self.listings[bot_name] = metadata

    def subscribe(self, firm: str, bot_name: str) -> None:
        self.subscriptions.setdefault(firm, []).append(bot_name)

    def list_available(self) -> List[str]:
        return list(self.listings.keys())

    def subscribers_of(self, bot_name: str) -> List[str]:
        return [firm for firm, bots in self.subscriptions.items() if bot_name in bots]
