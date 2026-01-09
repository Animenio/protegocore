from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from os import getenv


@dataclass(frozen=True)
class Settings:
    database_url: str = getenv("DATABASE_URL", "postgresql+psycopg://postgres:postgres@db:5432/protegocore")
    redis_url: str = getenv("REDIS_URL", "redis://redis:6379/0")
    provider_timeout_ms: int = int(getenv("PROVIDER_TIMEOUT_MS", "2000"))
    lock_ttl_ms: int = int(getenv("LOCK_TTL_MS", "1500"))
    rolling_avg_cache_ttl_s: int = int(getenv("ROLLING_AVG_CACHE_TTL_S", "10"))
    spend_cache_ttl_s: int = int(getenv("SPEND_CACHE_TTL_S", "10"))
    ratio_pause: Decimal = Decimal(getenv("RATIO_PAUSE", "1.35"))
    burst_pause_10m: int = int(getenv("BURST_PAUSE_10M", "2"))
    burst_pause_share_30m: Decimal = Decimal(getenv("BURST_PAUSE_SHARE_30M", "0.25"))


settings = Settings()
