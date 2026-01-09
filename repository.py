from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from protegocore.adapters.storage.sqlalchemy_models import (
    BundleLedgerEntryModel,
    PaymentBundleModel,
    ProviderStatusEventModel,
    ReconciliationJobRunModel,
)
from protegocore.domain.errors import IdempotencyConflict, IllegalStateTransition
from protegocore.observability.logging import log_event
from protegocore.utils.idempotency import hash_payload
from .state import BundleState, ensure_transition


@dataclass(frozen=True)
class PaymentBundle:
    bundle_id: str
    payload_hash: str
    user_id: str
    operator_id: str
    insurance_partner_id: str
    bps: int
    amount_total_cents: int
    amount_merchant_cents: int
    amount_fund_cents: int
    state: BundleState
    provider_payment_id: str | None
    provider_status: str | None
    decision_trace_id: str
    posting_group_id: str | None
    posted_at: datetime | None
    suspense_flag: bool
    error_reason: str | None
    timeout_deadline_ms: int
    cutoff_ms: int | None
    recon_attempts: int
    recon_exhausted: bool
    timeout_final: bool
    provider_status_observed_at: datetime | None


@dataclass(frozen=True)
class LedgerEntry:
    bundle_id: str
    seq_no: int
    posting_group_id: str
    account_code: str
    dr_cents: int
    cr_cents: int


@dataclass(frozen=True)
class ProviderStatusEvent:
    bundle_id: str
    provider_payment_id: str | None
    provider_event_id: str | None
    provider_status: str
    observed_at: datetime
    raw_payload: dict[str, Any] | None


@dataclass(frozen=True)
class ReconciliationJobRun:
    bundle_id: str
    attempt_no: int
    scheduled_for: datetime
    started_at: datetime | None
    finished_at: datetime | None
    outcome: str | None


class PaymentBundleRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_bundle(self, bundle_id: str, *, for_update: bool = False) -> PaymentBundle | None:
        stmt = select(PaymentBundleModel).where(PaymentBundleModel.bundle_id == bundle_id)
        if for_update:
            stmt = stmt.with_for_update()
        row = self.session.execute(stmt).scalar_one_or_none()
        return self._to_bundle(row) if row else None

    def create_or_get_bundle(
        self,
        *,
        bundle_id: str,
        payload_fields: dict[str, Any],
        user_id: str,
        operator_id: str,
        insurance_partner_id: str,
        bps: int,
        amount_total_cents: int,
        amount_merchant_cents: int,
        amount_fund_cents: int,
        decision_trace_id: str,
        timeout_deadline_ms: int,
        created_at: datetime | None = None,
    ) -> PaymentBundle:
        existing = self.get_bundle(bundle_id, for_update=True)
        payload_hash = hash_payload(payload_fields)
        if existing is not None:
            if existing.payload_hash != payload_hash:
                raise IdempotencyConflict("bundle_id reused with different payload")
            return existing
        created_at = created_at or datetime.now(timezone.utc)
        model = PaymentBundleModel(
            bundle_id=bundle_id,
            payload_hash=payload_hash,
            user_id=user_id,
            operator_id=operator_id,
            insurance_partner_id=insurance_partner_id,
            bps=bps,
            amount_total_cents=amount_total_cents,
            amount_merchant_cents=amount_merchant_cents,
            amount_fund_cents=amount_fund_cents,
            state=BundleState.PENDING.value,
            provider_payment_id=None,
            provider_status=None,
            decision_trace_id=decision_trace_id,
            suspense_flag=False,
            error_reason=None,
            timeout_deadline_ms=timeout_deadline_ms,
            cutoff_ms=None,
            recon_attempts=0,
            recon_exhausted=False,
            timeout_final=False,
            created_at=created_at,
            updated_at=created_at,
        )
        self.session.add(model)
        self.session.flush()
        return self._to_bundle(model)

    def update_provider(
        self,
        bundle_id: str,
        *,
        provider_payment_id: str | None,
        provider_status: str | None,
        observed_at: datetime | None = None,
    ) -> PaymentBundle:
        row = self.session.get(PaymentBundleModel, bundle_id)
        if row is None:
            raise IllegalStateTransition("Missing bundle")
        row_observed_at = row.provider_status_observed_at
        if row_observed_at is not None and row_observed_at.tzinfo is None:
            row_observed_at = row_observed_at.replace(tzinfo=timezone.utc)
        if observed_at is not None and observed_at.tzinfo is None:
            observed_at = observed_at.replace(tzinfo=timezone.utc)
        if provider_payment_id is not None and row.provider_payment_id is not None:
            if row.provider_payment_id != provider_payment_id:
                raise IllegalStateTransition("Provider idempotency violation")
        if provider_payment_id is not None:
            row.provider_payment_id = provider_payment_id
        if provider_status is not None:
            if observed_at is None or row_observed_at is None or observed_at >= row_observed_at:
                row.provider_status = provider_status
                row.provider_status_observed_at = observed_at
        self.session.flush()
        return self._to_bundle(row)

    def set_state(self, bundle_id: str, *, new_state: BundleState) -> PaymentBundle:
        row = self.session.get(PaymentBundleModel, bundle_id)
        if row is None:
            raise IllegalStateTransition("Missing bundle")
        current = BundleState(row.state)
        ensure_transition(current, new_state)
        row.state = new_state.value
        self.session.flush()
        log_event(
            level=20,
            message="bundle_state_transition",
            bundle_id=bundle_id,
            from_state=current.value,
            to_state=new_state.value,
        )
        return self._to_bundle(row)

    def update_reconciliation(
        self,
        bundle_id: str,
        *,
        recon_attempts: int,
        recon_exhausted: bool,
        timeout_final: bool,
    ) -> PaymentBundle:
        row = self.session.get(PaymentBundleModel, bundle_id)
        if row is None:
            raise IllegalStateTransition("Missing bundle")
        row.recon_attempts = recon_attempts
        row.recon_exhausted = recon_exhausted
        row.timeout_final = timeout_final
        self.session.flush()
        return self._to_bundle(row)

    def mark_error(self, bundle_id: str, *, reason: str, suspense_flag: bool) -> PaymentBundle:
        row = self.session.get(PaymentBundleModel, bundle_id)
        if row is None:
            raise IllegalStateTransition("Missing bundle")
        row.error_reason = reason
        if suspense_flag:
            row.suspense_flag = True
        self.session.flush()
        return self._to_bundle(row)

    def append_ledger_entries(self, entries: list[LedgerEntry]) -> None:
        for entry in entries:
            model = BundleLedgerEntryModel(
                entry_id=uuid4(),
                bundle_id=entry.bundle_id,
                seq_no=entry.seq_no,
                posting_group_id=entry.posting_group_id,
                account_code=entry.account_code,
                dr_cents=entry.dr_cents,
                cr_cents=entry.cr_cents,
            )
            self.session.add(model)
        self.session.flush()

    def list_ledger_entries(self, bundle_id: str) -> list[BundleLedgerEntryModel]:
        stmt = select(BundleLedgerEntryModel).where(BundleLedgerEntryModel.bundle_id == bundle_id).order_by(
            BundleLedgerEntryModel.seq_no
        )
        return list(self.session.execute(stmt).scalars().all())

    def next_ledger_seq(self, bundle_id: str) -> int:
        stmt = select(func.coalesce(func.max(BundleLedgerEntryModel.seq_no), 0)).where(
            BundleLedgerEntryModel.bundle_id == bundle_id
        )
        max_seq = int(self.session.execute(stmt).scalar_one())
        return max_seq + 1

    def record_provider_event(self, event: ProviderStatusEvent) -> bool:
        model = ProviderStatusEventModel(
            event_id=uuid4(),
            bundle_id=event.bundle_id,
            provider_payment_id=event.provider_payment_id,
            provider_event_id=event.provider_event_id,
            provider_status=event.provider_status,
            observed_at=event.observed_at,
            raw_payload=event.raw_payload,
        )
        self.session.add(model)
        try:
            self.session.flush()
        except IntegrityError:
            self.session.rollback()
            return False
        self.update_provider(
            event.bundle_id,
            provider_payment_id=event.provider_payment_id,
            provider_status=event.provider_status,
            observed_at=event.observed_at,
        )
        return True

    def set_posting_info(self, bundle_id: str, *, posting_group_id: str, posted_at: datetime) -> PaymentBundle:
        row = self.session.get(PaymentBundleModel, bundle_id)
        if row is None:
            raise IllegalStateTransition("Missing bundle")
        row.posting_group_id = posting_group_id
        row.posted_at = posted_at
        self.session.flush()
        return self._to_bundle(row)

    def create_reconciliation_run(self, run: ReconciliationJobRun) -> None:
        model = ReconciliationJobRunModel(
            run_id=uuid4(),
            bundle_id=run.bundle_id,
            attempt_no=run.attempt_no,
            scheduled_for=run.scheduled_for,
            started_at=run.started_at,
            finished_at=run.finished_at,
            outcome=run.outcome,
        )
        self.session.add(model)
        self.session.flush()

    def list_due_reconciliation_runs(self, now: datetime) -> list[ReconciliationJobRunModel]:
        stmt = select(ReconciliationJobRunModel).where(
            ReconciliationJobRunModel.scheduled_for <= now,
            ReconciliationJobRunModel.finished_at.is_(None),
        )
        return list(self.session.execute(stmt).scalars().all())

    def mark_reconciliation_started(self, run_id: UUID, started_at: datetime) -> None:
        row = self.session.get(ReconciliationJobRunModel, run_id)
        if row is None:
            raise IllegalStateTransition("Missing reconciliation run")
        row.started_at = started_at
        self.session.flush()

    def mark_reconciliation_finished(self, run_id: UUID, finished_at: datetime, outcome: str | None) -> None:
        row = self.session.get(ReconciliationJobRunModel, run_id)
        if row is None:
            raise IllegalStateTransition("Missing reconciliation run")
        row.finished_at = finished_at
        row.outcome = outcome
        self.session.flush()

    @staticmethod
    def _to_bundle(row: PaymentBundleModel) -> PaymentBundle:
        return PaymentBundle(
            bundle_id=row.bundle_id,
            payload_hash=row.payload_hash,
            user_id=row.user_id,
            operator_id=row.operator_id,
            insurance_partner_id=row.insurance_partner_id,
            bps=row.bps,
            amount_total_cents=row.amount_total_cents,
            amount_merchant_cents=row.amount_merchant_cents,
            amount_fund_cents=row.amount_fund_cents,
            state=BundleState(row.state),
            provider_payment_id=row.provider_payment_id,
            provider_status=row.provider_status,
            decision_trace_id=row.decision_trace_id,
            posting_group_id=row.posting_group_id,
            posted_at=row.posted_at,
            suspense_flag=row.suspense_flag,
            error_reason=row.error_reason,
            timeout_deadline_ms=row.timeout_deadline_ms,
            cutoff_ms=row.cutoff_ms,
            recon_attempts=row.recon_attempts,
            recon_exhausted=row.recon_exhausted,
            timeout_final=row.timeout_final,
            provider_status_observed_at=row.provider_status_observed_at,
        )


def utc_now() -> datetime:
    return datetime.now(timezone.utc)
