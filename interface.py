from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ProviderResult:
    status: str
    payload: dict[str, Any]


class PaymentProvider(ABC):
    @abstractmethod
    def supports_bundle(self) -> bool:
        raise NotImplementedError

    @abstractmethod
    def initiate_bundle(self, idem_key: str, legs: list[dict[str, Any]]) -> ProviderResult:
        raise NotImplementedError

    @abstractmethod
    def initiate_transfer(self, idem_key: str, leg: dict[str, Any]) -> ProviderResult:
        raise NotImplementedError

    @abstractmethod
    def check_status(self, idem_key: str) -> ProviderResult:
        raise NotImplementedError
