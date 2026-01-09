from __future__ import annotations

import threading
from dataclasses import dataclass
from typing import Iterable

from protegocore.core.ledger_entries import LedgerEntry


@dataclass(frozen=True)
class LedgerBatch:
    entries: tuple[LedgerEntry, ...]
    verification_hash: str


class LedgerServiceInMemory:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._batches: list[LedgerBatch] = []

    def post_transaction(self, entries: list[LedgerEntry], verification_hash: str) -> None:
        if not entries:
            raise ValueError("EMPTY_ENTRIES")
        total = sum(entry.signed_amount() for entry in entries)
        if total != 0:
            raise ValueError("LEDGER_NOT_BALANCED")
        batch = LedgerBatch(entries=tuple(entries), verification_hash=verification_hash)
        with self._lock:
            self._batches.append(batch)

    def all_entries(self) -> Iterable[LedgerEntry]:
        return [entry for batch in self._batches for entry in batch.entries]

    def batches(self) -> list[LedgerBatch]:
        return list(self._batches)
