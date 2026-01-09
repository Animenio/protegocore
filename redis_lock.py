from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RedisLock:
    key: str
    ttl_ms: int

    def acquire(self) -> bool:
        raise NotImplementedError("Redis lock will be implemented in step 2")

    def release(self) -> None:
        raise NotImplementedError("Redis lock will be implemented in step 2")
