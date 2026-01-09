from __future__ import annotations

from contextlib import contextmanager
import logging

import redis
from redis.exceptions import ConnectionError as RedisConnectionError

from protegocore.config import settings


redis_client = redis.Redis.from_url(settings.redis_url, decode_responses=True)
logger = logging.getLogger(__name__)


@contextmanager
def user_lock(user_id: str):
    lock_key = f"protego:lock:{user_id}"
    try:
        token = redis_client.set(lock_key, "1", nx=True, px=settings.lock_ttl_ms)
        if not token:
            raise RuntimeError("LOCK_NOT_ACQUIRED")
    except RedisConnectionError:
        logger.warning("redis_unavailable_lock_bypassed", extra={"user_id": user_id})
        token = None
    try:
        yield
    finally:
        if token:
            redis_client.delete(lock_key)
