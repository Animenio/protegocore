from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from protegocore.adapters.payments.interface import PaymentProvider, ProviderResult
from protegocore.domain.errors import ProviderRejected, ProviderTimeout


class MockProviderMode(str, Enum):
    ALWAYS_SUCCESS = "ALWAYS_SUCCESS"
    FAIL_B = "FAIL_B"
    FAIL_A = "FAIL_A"
    TIMEOUT = "TIMEOUT"


@dataclass(frozen=True)
class MockProviderConfig:
    supports_bundle: bool = True
    mode: MockProviderMode = MockProviderMode.ALWAYS_SUCCESS


class MockPaymentProvider(PaymentProvider):
    def __init__(self, config: MockProviderConfig | None = None) -> None:
        self._config = config or MockProviderConfig()
        self._store: dict[str, ProviderResult] = {}

    def supports_bundle(self) -> bool:
        return self._config.supports_bundle

    def initiate_bundle(self, idem_key: str, legs: list[dict[str, Any]]) -> ProviderResult:
        return self._simulate(idem_key, legs=legs)

    def initiate_transfer(self, idem_key: str, leg: dict[str, Any]) -> ProviderResult:
        return self._simulate(idem_key, leg=leg)

    def check_status(self, idem_key: str) -> ProviderResult:
        return self._store.get(idem_key, ProviderResult(status="TIMEOUT", payload={"reason": "pending"}))

    def set_status(self, idem_key: str, status: str, payload: dict[str, Any] | None = None) -> None:
        self._store[idem_key] = ProviderResult(status=status, payload=payload or {})

    def _simulate(self, idem_key: str, **payload: Any) -> ProviderResult:
        mode = self._config.mode
        if mode is MockProviderMode.TIMEOUT:
            self._store[idem_key] = ProviderResult(status="TIMEOUT", payload={"reason": "timeout"})
            raise ProviderTimeout("provider timeout")
        leg_id = payload.get("leg", {}).get("leg_id")
        if mode is MockProviderMode.FAIL_A and leg_id in {"A", "TOTAL"}:
            self._store[idem_key] = ProviderResult(status="REJECTED", payload={"reason": "rejected"})
            raise ProviderRejected("provider rejected")
        if mode is MockProviderMode.FAIL_B and leg_id in {"B", "TOTAL"}:
            self._store[idem_key] = ProviderResult(status="REJECTED", payload={"reason": "rejected"})
            raise ProviderRejected("provider rejected")
        if mode is MockProviderMode.FAIL_A and "legs" in payload:
            self._store[idem_key] = ProviderResult(status="REJECTED", payload={"reason": "rejected"})
            raise ProviderRejected("provider rejected")
        if mode is MockProviderMode.FAIL_B and "legs" in payload:
            self._store[idem_key] = ProviderResult(status="REJECTED", payload={"reason": "rejected"})
            raise ProviderRejected("provider rejected")

        result = ProviderResult(status="APPROVED", payload={"result": "ok", **payload})
        self._store[idem_key] = result
        return result
