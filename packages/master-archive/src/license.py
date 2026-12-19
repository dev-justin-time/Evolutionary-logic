"""License service, feature flags, and usage metering.

Wallet address is the user identity. Paid features require an active NFT license.
"""

import time
from typing import Any, Dict, Optional, Set

try:
    from .smart_contract import SmartContractStore
except Exception:
    from smart_contract import SmartContractStore

FEATURES = {
    "basic_takeoff": False,
    "basic_estimate": False,
    "basic_clash": False,
    "persistent_storage": True,
    "multi_user": True,
    "advanced_formulas": True,
    "spatial_rendering": True,
    "gui_pages": True,
    "swarm_coordination": True,
    "gpu_optimization": True,
    "feedback_automation": True,
    "analytics_dashboards": True,
    "external_bim": True,
}


class LicenseService:
    def __init__(self, nft_store: Optional[SmartContractStore] = None):
        self.licenses: Dict[str, Set[str]] = {}
        self.nft_store = nft_store or SmartContractStore()

    def grant(self, user_id: str, features: Set[str]) -> None:
        # user_id is a wallet address
        self.licenses.setdefault(user_id, set()).update(features)

    def revoke(self, user_id: str, feature: str) -> None:
        if user_id in self.licenses:
            self.licenses[user_id].discard(feature)

    def has_active_license(self, wallet: str) -> bool:
        return self.nft_store.active_nft_for_wallet(wallet) is not None

    def has(self, user_id: str, feature: str) -> bool:
        # free features always available
        if feature not in FEATURES or not FEATURES[feature]:
            return True
        # paid features require an active NFT license for the wallet
        if not self.has_active_license(user_id):
            return False
        return True

    def list_features(self, user_id: str) -> Set[str]:
        if not self.has_active_license(user_id):
            return set()
        return set(self.licenses.get(user_id, set())) | set(FEATURES.keys())


class FeatureFlags:
    def __init__(self, license_service: LicenseService):
        self.ls = license_service

    def enabled(self, user_id: str, feature: str) -> bool:
        return self.ls.has(user_id, feature)


class UsageMeter:
    def __init__(self):
        self.counts: Dict[str, Dict[str, int]] = {}

    def record(self, user_id: str, feature: str, amount: int = 1) -> None:
        self.counts.setdefault(user_id, {}).setdefault(feature, 0)
        self.counts[user_id][feature] += amount

    def usage(self, user_id: str) -> Dict[str, int]:
        return dict(self.counts.get(user_id, {}))

    def total(self, feature: str) -> int:
        return sum(u.get(feature, 0) for u in self.counts.values())


class LicenseMiddleware:
    def __init__(self, license_service: LicenseService, feature: str):
        self.ls = license_service
        self.feature = feature

    def check(self, user_id: str) -> bool:
        return self.ls.has(user_id, self.feature)
