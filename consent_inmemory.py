from __future__ import annotations

from datetime import datetime

from protegocore.domain.consent import ConsentKey, ConsentRecord
from protegocore.interfaces.consent_store import ConsentStore


class ConsentStoreInMemory(ConsentStore):
    def __init__(self) -> None:
        self._records: dict[ConsentKey, ConsentRecord] = {}

    def get_active(self, user_id: str, merchant_id: str, now_utc: datetime) -> ConsentRecord | None:
        record = self._records.get(ConsentKey(user_id=user_id, merchant_id=merchant_id))
        if record is None:
            return None
        if record.status != "ACTIVE":
            return None
        if record.expires_at_utc and now_utc >= record.expires_at_utc:
            return None
        return record

    def save(self, consent: ConsentRecord) -> None:
        key = ConsentKey(user_id=consent.user_id, merchant_id=consent.merchant_id)
        self._records[key] = consent

    def revoke(self, user_id: str, merchant_id: str) -> None:
        key = ConsentKey(user_id=user_id, merchant_id=merchant_id)
        record = self._records.get(key)
        if record:
            self._records[key] = ConsentRecord(
                user_id=record.user_id,
                merchant_id=record.merchant_id,
                aspsp_id=record.aspsp_id,
                consent_token=record.consent_token,
                created_at_utc=record.created_at_utc,
                expires_at_utc=record.expires_at_utc,
                max_amount_per_tx_minor=record.max_amount_per_tx_minor,
                max_amount_per_period_minor=record.max_amount_per_period_minor,
                period=record.period,
                status="REVOKED",
            )
