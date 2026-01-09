from __future__ import annotations

from protegocore.domain.aspsp_capabilities import AspspCapability
from protegocore.interfaces.capability_store import CapabilityStore


class CapabilityStoreInMemory(CapabilityStore):
    def __init__(self) -> None:
        self._caps: dict[str, AspspCapability] = {}

    def get(self, aspsp_id: str) -> AspspCapability | None:
        return self._caps.get(aspsp_id)

    def upsert(self, cap: AspspCapability) -> None:
        self._caps[cap.aspsp_id] = cap
