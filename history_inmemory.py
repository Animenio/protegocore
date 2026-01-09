from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from protegocore.gate.ports import TransactionHistoryStore


@dataclass(frozen=True)
class FinalizedDeposit:
    timestamp_utc: datetime
    amount_minor: int


class TransactionHistoryStoreInMemory(TransactionHistoryStore):
    def __init__(self, deposits: list[FinalizedDeposit] | None = None) -> None:
        self._deposits = deposits or []

    def add_deposit(self, timestamp_utc: datetime, amount_minor: int) -> None:
        self._deposits.append(FinalizedDeposit(timestamp_utc=timestamp_utc, amount_minor=amount_minor))

    def sum_finalized_deposits(self, user_id: str, start_utc: datetime, end_utc: datetime) -> int:
        return sum(
            deposit.amount_minor
            for deposit in self._deposits
            if start_utc <= deposit.timestamp_utc <= end_utc
        )

    def sum_finalized_deposits_90d(self, user_id: str, end_utc: datetime) -> int:
        start_utc = end_utc - timedelta(days=90)
        return sum(
            deposit.amount_minor
            for deposit in self._deposits
            if start_utc < deposit.timestamp_utc <= end_utc
        )
