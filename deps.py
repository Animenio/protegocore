from __future__ import annotations

from contextlib import contextmanager

from sqlalchemy.orm import Session

from protegocore.db import SessionLocal
from protegocore.providers.mock import MockPaymentProvider


@contextmanager
def get_session() -> Session:
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_provider() -> MockPaymentProvider:
    return MockPaymentProvider(supports_bundle_mode=True)
