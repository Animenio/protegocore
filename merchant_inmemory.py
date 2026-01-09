from __future__ import annotations

from protegocore.domain.merchant_registry import MerchantRecord
from protegocore.interfaces.merchant_store import MerchantStore


class MerchantStoreInMemory(MerchantStore):
    def __init__(self) -> None:
        self._merchants: dict[str, MerchantRecord] = {}

    def get(self, merchant_id: str) -> MerchantRecord | None:
        return self._merchants.get(merchant_id)

    def upsert(self, merchant: MerchantRecord) -> None:
        if merchant.mcc != "7995":
            raise ValueError("MCC_NOT_SUPPORTED")
        self._merchants[merchant.merchant_id] = merchant
