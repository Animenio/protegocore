from __future__ import annotations

from enum import Enum

from protegocore.domain.errors import IllegalStateTransition


class BundleState(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    TIMEOUT = "TIMEOUT"
    ERROR = "ERROR"


_ALLOWED_TRANSITIONS: dict[BundleState, set[BundleState]] = {
    BundleState.PENDING: {BundleState.APPROVED, BundleState.REJECTED, BundleState.TIMEOUT, BundleState.ERROR},
    BundleState.TIMEOUT: {BundleState.APPROVED, BundleState.REJECTED, BundleState.ERROR, BundleState.TIMEOUT},
    BundleState.APPROVED: {BundleState.APPROVED},
    BundleState.REJECTED: {BundleState.REJECTED},
    BundleState.ERROR: {BundleState.ERROR},
}


def ensure_transition(current: BundleState, new: BundleState) -> None:
    allowed = _ALLOWED_TRANSITIONS.get(current, set())
    if new not in allowed:
        raise IllegalStateTransition(f"Illegal transition {current.value} -> {new.value}")

