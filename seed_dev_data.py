from __future__ import annotations

import os
from datetime import datetime, timezone

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from protegocore.adapters.storage.sqlalchemy_models import Base, SpendAggregate, User

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@postgres:5432/protegocore")


def main() -> None:
    engine = create_engine(DATABASE_URL, future=True)
    Base.metadata.create_all(engine)

    now = datetime.now(timezone.utc)
    month_key = int(now.strftime("%Y%m"))

    with Session(engine) as session:
        user = User(
            user_id="user-1",
            monthly_limit_cents=500_000,
            savings_pct_bps=500,
            cooldown_until_ms=0,
        )
        user2 = User(
            user_id="user-2",
            monthly_limit_cents=250_000,
            savings_pct_bps=750,
            cooldown_until_ms=0,
        )
        session.merge(user)
        session.merge(user2)

        spend = SpendAggregate(
            user_id="user-1",
            month_key=month_key,
            spend_monthly_cents=12_000,
            rolling_avg_3m_cents=10_000,
        )
        session.merge(spend)
        session.commit()

    print("Seeded sample users and spend aggregates")


if __name__ == "__main__":
    main()
