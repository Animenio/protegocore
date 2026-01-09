from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from protegocore.adapters.capability_inmemory import CapabilityStoreInMemory
from protegocore.adapters.cooldown_inmemory import CooldownStoreInMemory
from protegocore.adapters.consent_inmemory import ConsentStoreInMemory
from protegocore.adapters.history_inmemory import TransactionHistoryStoreInMemory
from protegocore.adapters.idempotency_inmemory import IdempotencyStoreInMemory
from protegocore.adapters.ledger_inmemory import LedgerServiceInMemory
from protegocore.adapters.merchant_inmemory import MerchantStoreInMemory
from protegocore.adapters.payments.interface import PaymentProvider
from protegocore.adapters.payments.mock_provider import MockPaymentProvider, MockProviderConfig, MockProviderMode
from protegocore.adapters.provider_mock import MockProviderAdapter, ProviderMockConfig
from protegocore.adapters.storage.repositories import SpendRepo, UsersRepo
from protegocore.adapters.storage.session import get_db_session
from protegocore.api.schemas import (
    ConsentSetupRequest,
    ConsentSetupResponse,
    DecisionResponse,
    DepositRequest,
    UserSettingsPatch,
    UserSettingsResponse,
    UserStatusResponse,
)
from protegocore.domain.aspsp_capabilities import AspspCapability
from protegocore.domain.consent import ConsentRecord
from protegocore.domain.merchant_registry import MerchantRecord
from protegocore.domain.provider_codes import PaymentOutcome
from protegocore.domain.types import NextAction, ReasonCode, TxStatus
from protegocore.gate.domain import UserPolicyConfig
from protegocore.gate.service import ProtegoGateService
from protegocore.routing.hybrid_router import HybridRouter
from protegocore.ledger.repository import LedgerRepository
from protegocore.services.orchestrator import OrchestratorService
from protegocore.utils.trace import format_trace_line, generate_trace_id, now_iso_utc
from protegocore.workers.reconciliation import PendingTxStoreInMemory

router = APIRouter(prefix="/v1")


def get_provider() -> PaymentProvider:
    if _demo_mode_enabled():
        return MockPaymentProvider(MockProviderConfig(supports_bundle=True, mode=MockProviderMode.ALWAYS_SUCCESS))
    return MockPaymentProvider()


def _demo_mode_enabled() -> bool:
    return os.getenv("PROTEGO_DEMO_MODE", "false").lower() == "true"


_IDEMPOTENCY_STORE = IdempotencyStoreInMemory()
_LEDGER_STORE = LedgerServiceInMemory()
_PENDING_STORE = PendingTxStoreInMemory()
_HISTORY_STORE = TransactionHistoryStoreInMemory()
_COOLDOWN_STORE = CooldownStoreInMemory()
_CONSENT_STORE = ConsentStoreInMemory()
_CAPABILITY_STORE = CapabilityStoreInMemory()
_MERCHANT_STORE = MerchantStoreInMemory()
_GATE_SERVICE = ProtegoGateService(history=_HISTORY_STORE, cooldown=_COOLDOWN_STORE)
_GATE_CONFIG = UserPolicyConfig(weekly_limit_minor=1_000_000, cooldown_k=4, cooldown_window_hours=12)
_ROUTER = HybridRouter(pis_whitelist=set())

_MERCHANT_STORE.upsert(
    MerchantRecord(
        merchant_id="merchant-1",
        legal_name="Protego Gaming",
        iban="IT00X000000000000000000000",
        mcc="7995",
        instant_required=True,
    )
)
_CAPABILITY_STORE.upsert(
    AspspCapability(
        aspsp_id="bank-1",
        supports_spaa_drp=True,
        supports_pis_sct_inst=True,
        last_checked_utc=datetime.now(timezone.utc),
    )
)


def _provider_adapter() -> MockProviderAdapter:
    provider_mode = os.getenv("PROTEGO_PROVIDER_MODE", "VRP")
    outcome = os.getenv("PROTEGO_PROVIDER_OUTCOME", "SUCCESS")
    return MockProviderAdapter(ProviderMockConfig(provider_mode=provider_mode, outcome=outcome))


def _orchestrator() -> OrchestratorService:
    return OrchestratorService(
        gate=_GATE_SERVICE,
        policy_config=_GATE_CONFIG,
        consent_store=_CONSENT_STORE,
        merchant_store=_MERCHANT_STORE,
        capability_store=_CAPABILITY_STORE,
        router=_ROUTER,
        idem=_IDEMPOTENCY_STORE,
        provider=_provider_adapter(),
        ledger=_LEDGER_STORE,
        pending_store=_PENDING_STORE,
    )


@router.post("/transactions/deposit", response_model=DecisionResponse)
def deposit(
    request: DepositRequest,
    session: Session = Depends(get_db_session),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    provider: PaymentProvider = Depends(get_provider),
) -> DecisionResponse:
    _ = session, idempotency_key, provider
    response = _orchestrator().execute_deposit(request)
    if response.status == TxStatus.TIMEOUT:
        return JSONResponse(status_code=status.HTTP_504_GATEWAY_TIMEOUT, content=response.model_dump())
    if response.status == TxStatus.REJECTED:
        return JSONResponse(status_code=status.HTTP_403_FORBIDDEN, content=response.model_dump())
    if response.status == TxStatus.ERROR:
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content=response.model_dump())
    return response


@router.post("/consents/setup", response_model=ConsentSetupResponse)
def setup_consent(request: ConsentSetupRequest) -> ConsentSetupResponse:
    trace_steps = ["Consent setup start"]
    decision_trace_id = generate_trace_id()
    timestamp = now_iso_utc()
    now_utc = datetime.now(timezone.utc)
    provider = _provider_adapter()
    result = provider.create_consent(
        request.user_id,
        request.merchant_id,
        {
            "aspsp_id": request.aspsp_id,
            "max_amount_per_tx": request.max_amount_per_tx,
            "max_amount_per_period": request.max_amount_per_period,
            "period": request.period,
            "validity_days": request.validity_days,
        },
    )
    if result.outcome == PaymentOutcome.UNSUPPORTED:
        trace_steps.append("Consent unsupported")
        return ConsentSetupResponse(
            status=TxStatus.REJECTED,
            reason_code=ReasonCode.BLOCK_REGION_UNSUPPORTED,
            next_action=NextAction.UPDATE_METHOD,
            decision_trace_id=decision_trace_id,
            timestamp=timestamp,
            ui_message="Consenso non supportato.",
            trace=[format_trace_line(step) for step in trace_steps],
            consent_token=None,
        )
    if result.outcome == PaymentOutcome.ERROR or result.consent_token is None:
        trace_steps.append("Consent error")
        return ConsentSetupResponse(
            status=TxStatus.ERROR,
            reason_code=ReasonCode.PROVIDER_ERROR,
            next_action=NextAction.RETRY_IMMEDIATE,
            decision_trace_id=decision_trace_id,
            timestamp=timestamp,
            ui_message="Errore consenso.",
            trace=[format_trace_line(step) for step in trace_steps],
            consent_token=None,
        )

    expires_at = now_utc + timedelta(days=request.validity_days)
    _CONSENT_STORE.save(
        ConsentRecord(
            user_id=request.user_id,
            merchant_id=request.merchant_id,
            aspsp_id=request.aspsp_id,
            consent_token=result.consent_token,
            created_at_utc=now_utc,
            expires_at_utc=expires_at,
            max_amount_per_tx_minor=request.max_amount_per_tx,
            max_amount_per_period_minor=request.max_amount_per_period,
            period=request.period,
            status="ACTIVE",
        )
    )
    trace_steps.append("Consent saved")
    return ConsentSetupResponse(
        status=TxStatus.APPROVED,
        reason_code=ReasonCode.ALLOW_OK,
        next_action=NextAction.PROCEED,
        decision_trace_id=decision_trace_id,
        timestamp=timestamp,
        ui_message="Consenso attivo.",
        trace=[format_trace_line(step) for step in trace_steps],
        consent_token=result.consent_token,
    )


@router.get("/audit/ledger")
def audit_ledger(
    session: Session = Depends(get_db_session),
    user_id: str | None = Query(default=None),
    from_ts: int | None = Query(default=None),
    to_ts: int | None = Query(default=None),
) -> list[dict[str, object]]:
    ledger_repo = LedgerRepository(session)
    rows = ledger_repo.list_for_audit(user_id=user_id, from_ts=from_ts, to_ts=to_ts)
    return [
        {
            "ts_ms": row.ts_ms,
            "status": row.state.value,
            "alloc_a_cents": row.alloc_a_cents,
            "alloc_b_cents": row.alloc_b_cents,
            "reason_code": row.reason_code,
        }
        for row in rows
    ]


@router.patch("/users/{user_id}/settings", response_model=UserSettingsResponse)
def patch_user_settings(
    user_id: str,
    payload: UserSettingsPatch,
    session: Session = Depends(get_db_session),
) -> UserSettingsResponse:
    if payload.monthly_limit_cents is None or payload.savings_pct_bps is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="MISSING_FIELDS")
    if payload.monthly_limit_cents <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="INVALID_MONTHLY_LIMIT")
    if payload.savings_pct_bps < 500:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="INVALID_SAVINGS_PCT")

    users_repo = UsersRepo(session)
    user = users_repo.upsert_user_settings(
        user_id=user_id,
        monthly_limit_cents=payload.monthly_limit_cents,
        savings_pct_bps=payload.savings_pct_bps,
    )
    if payload.reset_cooldown:
        users_repo.set_cooldown(user_id, 0)
        user = users_repo.get_user(user_id) or user

    return UserSettingsResponse(
        user_id=user.user_id,
        monthly_limit_cents=user.monthly_limit_cents,
        savings_pct_bps=user.savings_pct_bps,
        cooldown_until_ms=user.cooldown_until_ms,
    )


@router.get("/users/{user_id}/status", response_model=UserStatusResponse)
def user_status(user_id: str, session: Session = Depends(get_db_session)) -> UserStatusResponse:
    users_repo = UsersRepo(session)
    spend_repo = SpendRepo(session)
    ledger_repo = LedgerRepository(session)

    user = users_repo.get_user(user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="USER_NOT_FOUND")

    month_key = int(datetime.now(timezone.utc).strftime("%Y%m"))
    spend = spend_repo.get_monthly(user_id, month_key)
    active_debt = ledger_repo.get_active_debt(user_id)
    open_total = active_debt.amount_outstanding if active_debt else 0

    return UserStatusResponse(
        user_id=user.user_id,
        monthly_limit_cents=user.monthly_limit_cents,
        savings_pct_bps=user.savings_pct_bps,
        cooldown_until_ms=user.cooldown_until_ms,
        spend_monthly_cents=spend.spend_monthly_cents if spend else 0,
        rolling_avg_3m_cents=spend.rolling_avg_3m_cents if spend else 0,
        open_compensation_cents=open_total,
    )
