from __future__ import annotations

import uuid
from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from protegocore.adapters.storage.sqlalchemy_models import BehavioralEvent, SpendAggregate, User
from protegocore.ledger.repository import LedgerRepository


@dataclass(frozen=True)
class RepositoryBundle:
    users: "UsersRepo"
    spend: "SpendRepo"
    ledger: LedgerRepository
    behavioral: "BehavioralRepo"


@dataclass
class UsersRepo:
    session: Session

    def get_user(self, user_id: str) -> User | None:
        return self.session.get(User, user_id)

    def upsert_user_settings(self, user_id: str, monthly_limit_cents: int, savings_pct_bps: int) -> User:
        user = self.session.get(User, user_id)
        if user is None:
            user = User(
                user_id=user_id,
                monthly_limit_cents=monthly_limit_cents,
                savings_pct_bps=savings_pct_bps,
                cooldown_until_ms=0,
            )
            self.session.add(user)
        else:
            user.monthly_limit_cents = monthly_limit_cents
            user.savings_pct_bps = savings_pct_bps
        self.session.flush()
        return user

    def set_cooldown(self, user_id: str, until_ms: int) -> None:
        user = self.session.get(User, user_id)
        if user is None:
            user = User(
                user_id=user_id,
                monthly_limit_cents=0,
                savings_pct_bps=500,
                cooldown_until_ms=until_ms,
            )
            self.session.add(user)
        else:
            user.cooldown_until_ms = until_ms
        self.session.flush()


@dataclass
class SpendRepo:
    session: Session

    def get_monthly(self, user_id: str, month_key: int) -> SpendAggregate | None:
        return self.session.get(SpendAggregate, {"user_id": user_id, "month_key": month_key})

    def upsert_monthly(
        self, user_id: str, month_key: int, spend_monthly_cents: int, rolling_avg_3m_cents: int
    ) -> SpendAggregate:
        spend = self.get_monthly(user_id, month_key)
        if spend is None:
            spend = SpendAggregate(
                user_id=user_id,
                month_key=month_key,
                spend_monthly_cents=spend_monthly_cents,
                rolling_avg_3m_cents=rolling_avg_3m_cents,
            )
            self.session.add(spend)
        else:
            spend.spend_monthly_cents = spend_monthly_cents
            spend.rolling_avg_3m_cents = rolling_avg_3m_cents
        self.session.flush()
        return spend


@dataclass
class BehavioralRepo:
    session: Session

    def insert_event(self, user_id: str, ts_ms: int, amount_cents: int, mcc: str, merchant_ref: str) -> BehavioralEvent:
        event = BehavioralEvent(
            event_id=uuid.uuid4(),
            user_id=user_id,
            ts_ms=ts_ms,
            amount_cents=amount_cents,
            mcc=mcc,
            merchant_ref=merchant_ref,
        )
        self.session.add(event)
        self.session.flush()
        return event

    def count_events(self, user_id: str, since_ts_ms: int) -> int:
        stmt = select(func.count()).select_from(BehavioralEvent).where(
            BehavioralEvent.user_id == user_id,
            BehavioralEvent.ts_ms >= since_ts_ms,
        )
        return int(self.session.execute(stmt).scalar_one())

    def sum_amount(self, user_id: str, since_ts_ms: int) -> int:
        stmt = select(func.coalesce(func.sum(BehavioralEvent.amount_cents), 0)).where(
            BehavioralEvent.user_id == user_id,
            BehavioralEvent.ts_ms >= since_ts_ms,
        )
        return int(self.session.execute(stmt).scalar_one())
