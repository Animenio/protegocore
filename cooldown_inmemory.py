from __future__ import annotations

from datetime import datetime

from protegocore.gate.ports import CooldownStore


class CooldownStoreInMemory(CooldownStore):
    def __init__(self) -> None:
        self._cooldowns: dict[str, datetime] = {}

    def is_cooldown_active(self, user_id: str, now_utc: datetime) -> bool:
        expires_at = self._cooldowns.get(user_id)
        if expires_at is None:
            return False
        return now_utc < expires_at

    def set_cooldown(self, user_id: str, expires_at_utc: datetime) -> None:
        self._cooldowns[user_id] = expires_at_utc
