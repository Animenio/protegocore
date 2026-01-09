from __future__ import annotations

from dataclasses import dataclass

from protegocore.domain.iso_codes import AB05, AM04, RR04

from protegocore.domain.provider_codes import (
    PaymentOutcome,
    ProviderConsentResult,
    ProviderPaymentResult,
    RejectReason,
)


@dataclass(frozen=True)
class ProviderMockConfig:
    provider_mode: str = "VRP"
    outcome: str = "SUCCESS"
    supports_3ds: bool = True


class MockProviderAdapter:
    def __init__(self, config: ProviderMockConfig | dict[str, object] | None = None) -> None:
        if config is None:
            self._config = ProviderMockConfig()
        elif isinstance(config, dict):
            self._config = ProviderMockConfig(**config)
        else:
            self._config = config

    @property
    def supports_3ds(self) -> bool:
        return self._config.supports_3ds

    def create_consent(self, user_id: str, merchant_id: str, params: dict[str, object]) -> ProviderConsentResult:
        if self._config.provider_mode == "VRP" and self._config.outcome == "UNSUPPORTED":
            return ProviderConsentResult(
                outcome=PaymentOutcome.UNSUPPORTED,
                consent_token=None,
                raw={"user_id": user_id, "merchant_id": merchant_id, "params": params},
            )
        token = f"CONSENT-{user_id}-{merchant_id}"
        return ProviderConsentResult(
            outcome=PaymentOutcome.ACWC,
            consent_token=token,
            raw={"user_id": user_id, "merchant_id": merchant_id, "params": params},
        )

    def initiate_payment_with_consent(self, consent_token: str, amount_minor: int, currency: str) -> ProviderPaymentResult:
        if self._config.provider_mode == "PIS":
            return ProviderPaymentResult(
                outcome=PaymentOutcome.ERROR,
                reject_reason=None,
                raw={"consent_token": consent_token, "amount_minor": amount_minor, "currency": currency},
            )
        outcome = self._config.outcome
        if outcome == "SUCCESS":
            result = ProviderPaymentResult(
                outcome=PaymentOutcome.ACWC,
                reject_reason=None,
                raw={"consent_token": consent_token, "amount_minor": amount_minor, "currency": currency},
            )
        elif outcome == "TIMEOUT":
            result = ProviderPaymentResult(
                outcome=PaymentOutcome.TIMEOUT,
                reject_reason=None,
                raw={"consent_token": consent_token, "amount_minor": amount_minor, "currency": currency},
            )
        elif outcome == "RJCT_AM04":
            result = ProviderPaymentResult(
                outcome=PaymentOutcome.RJCT,
                reject_reason=RejectReason.INSUFFICIENT_FUNDS,
                raw={"code": "RJCT", "reason": AM04},
            )
        elif outcome == "RJCT_RR04":
            result = ProviderPaymentResult(
                outcome=PaymentOutcome.RJCT,
                reject_reason=RejectReason.MCC_BLOCK,
                raw={"code": "RJCT", "reason": RR04},
            )
        elif outcome == "SOFT_DECLINE":
            result = ProviderPaymentResult(
                outcome=PaymentOutcome.RJCT,
                reject_reason=RejectReason.SOFT_DECLINE,
                raw={"code": "RJCT", "reason": "SOFT_DECLINE"},
            )
        elif outcome == "UNSUPPORTED":
            result = ProviderPaymentResult(
                outcome=PaymentOutcome.UNSUPPORTED,
                reject_reason=None,
                raw={"code": "UNSUPPORTED"},
            )
        else:
            result = ProviderPaymentResult(
                outcome=PaymentOutcome.ERROR,
                reject_reason=None,
                raw={"code": "ERROR"},
            )
        return ProviderPaymentResult(
            outcome=result.outcome,
            reject_reason=result.reject_reason,
            raw=result.raw,
        )

    def initiate_pis_instant_payment(
        self,
        amount_minor: int,
        currency: str,
        creditor_iban: str,
        end_to_end_id: str,
    ) -> ProviderPaymentResult:
        if self._config.provider_mode != "PIS":
            return ProviderPaymentResult(
                outcome=PaymentOutcome.ERROR,
                reject_reason=None,
                raw={"code": "ERROR"},
            )
        outcome = self._config.outcome
        if outcome == "SUCCESS":
            return ProviderPaymentResult(
                outcome=PaymentOutcome.ACWC,
                reject_reason=None,
                raw={"code": "ACSC", "amount_minor": amount_minor, "currency": currency},
            )
        if outcome == "TIMEOUT":
            return ProviderPaymentResult(
                outcome=PaymentOutcome.TIMEOUT,
                reject_reason=None,
                raw={"code": "TIMEOUT", "reason": AB05},
            )
        if outcome == "RJCT_AM04":
            return ProviderPaymentResult(
                outcome=PaymentOutcome.RJCT,
                reject_reason=RejectReason.INSUFFICIENT_FUNDS,
                raw={"code": "RJCT", "reason": AM04},
            )
        if outcome == "RJCT_RR04":
            return ProviderPaymentResult(
                outcome=PaymentOutcome.RJCT,
                reject_reason=RejectReason.MCC_BLOCK,
                raw={"code": "RJCT", "reason": RR04},
            )
        if outcome == "UNSUPPORTED":
            return ProviderPaymentResult(
                outcome=PaymentOutcome.UNSUPPORTED,
                reject_reason=None,
                raw={"code": "UNSUPPORTED"},
            )
        return ProviderPaymentResult(
            outcome=PaymentOutcome.ERROR,
            reject_reason=None,
            raw={"code": "ERROR"},
        )

    def get_status(self, ref_id: str) -> ProviderPaymentResult:
        outcome = self._config.outcome
        if outcome == "SUCCESS":
            result = ProviderPaymentResult(
                outcome=PaymentOutcome.ACWC,
                reject_reason=None,
                raw={"ref_id": ref_id, "code": "ACSC"},
            )
        elif outcome == "TIMEOUT":
            result = ProviderPaymentResult(
                outcome=PaymentOutcome.TIMEOUT,
                reject_reason=None,
                raw={"ref_id": ref_id, "code": "TIMEOUT", "reason": AB05},
            )
        elif outcome == "RJCT_AM04":
            result = ProviderPaymentResult(
                outcome=PaymentOutcome.RJCT,
                reject_reason=RejectReason.INSUFFICIENT_FUNDS,
                raw={"ref_id": ref_id, "code": "RJCT", "reason": AM04},
            )
        elif outcome == "RJCT_RR04":
            result = ProviderPaymentResult(
                outcome=PaymentOutcome.RJCT,
                reject_reason=RejectReason.MCC_BLOCK,
                raw={"ref_id": ref_id, "code": "RJCT", "reason": RR04},
            )
        elif outcome == "SOFT_DECLINE":
            result = ProviderPaymentResult(
                outcome=PaymentOutcome.RJCT,
                reject_reason=RejectReason.SOFT_DECLINE,
                raw={"ref_id": ref_id, "code": "RJCT", "reason": "SOFT_DECLINE"},
            )
        elif outcome == "UNSUPPORTED":
            result = ProviderPaymentResult(
                outcome=PaymentOutcome.UNSUPPORTED,
                reject_reason=None,
                raw={"ref_id": ref_id, "code": "UNSUPPORTED"},
            )
        else:
            result = ProviderPaymentResult(
                outcome=PaymentOutcome.ERROR,
                reject_reason=None,
                raw={"ref_id": ref_id, "code": "ERROR"},
            )
        return result
