from __future__ import annotations

import threading
import time
from dataclasses import dataclass

from protegocore.interfaces.idempotency import IdempotencyRecord


@dataclass
class _IdemRecord:
    status: str
    payload: dict[str, object] | None
    expires_at: float


class IdempotencyStoreInMemory:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._records: dict[str, _IdemRecord] = {}

    def lock_and_get(self, key: str, ttl_seconds: int) -> IdempotencyRecord | None:
        now = time.time()
        with self._lock:
            record = self._records.get(key)
            if record and record.expires_at <= now:
                del self._records[key]
                record = None
            if record is None:
                self._records[key] = _IdemRecord(
                    status="IN_PROGRESS",
                    payload=None,
                    expires_at=now + ttl_seconds,
                )
                return None
            return IdempotencyRecord(status=record.status, payload=record.payload, expires_at=record.expires_at)

    def save_result(self, key: str, payload: dict[str, object]) -> None:
        with self._lock:
            record = self._records.get(key)
            expires_at = record.expires_at if record else time.time() + 3600
            self._records[key] = _IdemRecord(status="COMPLETED", payload=payload, expires_at=expires_at)
