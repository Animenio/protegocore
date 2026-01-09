from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    JSON,
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.sql import expression
from sqlalchemy.types import Uuid


class Base(DeclarativeBase):
    pass


def _jsonb() -> JSON:
    return JSON().with_variant(JSONB, "postgresql")


class User(Base):
    __tablename__ = "users"

    user_id: Mapped[str] = mapped_column(Text, primary_key=True)
    monthly_limit_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    savings_pct_bps: Mapped[int] = mapped_column(Integer, nullable=False)
    cooldown_until_ms: Mapped[int] = mapped_column(BigInteger, nullable=False, server_default="0")
    weekly_limit_cents: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    weekly_limit_set_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_limit_change_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    cooldown_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class SpendAggregate(Base):
    __tablename__ = "spend_aggregates"

    user_id: Mapped[str] = mapped_column(Text, ForeignKey("users.user_id"), primary_key=True)
    month_key: Mapped[int] = mapped_column(Integer, primary_key=True)
    spend_monthly_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    rolling_avg_3m_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class LedgerTransaction(Base):
    __tablename__ = "ledger_transactions"

    tx_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    idem_key: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    idem_body_hash: Mapped[str] = mapped_column(Text, nullable=False)
    user_id: Mapped[str] = mapped_column(Text, ForeignKey("users.user_id"), nullable=False)
    ts_ms: Mapped[int] = mapped_column(BigInteger, nullable=False)
    mcc: Mapped[str] = mapped_column(Text, nullable=False)
    merchant_ref: Mapped[str] = mapped_column(Text, nullable=False)
    total_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    alloc_a_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    alloc_b_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False)
    reason_code: Mapped[str | None] = mapped_column(Text, nullable=True)
    alert: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=expression.false())
    features_json: Mapped[dict[str, Any]] = mapped_column(_jsonb(), nullable=False, default=dict)
    provider_payload_json: Mapped[dict[str, Any]] = mapped_column(_jsonb(), nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class PaymentTransactionModel(Base):
    __tablename__ = "payment_transactions"

    tx_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[str] = mapped_column(Text, ForeignKey("users.user_id"), nullable=False)
    idempotency_key: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    payload_hash: Mapped[str] = mapped_column(Text, nullable=False)
    state: Mapped[str] = mapped_column(Text, nullable=False)
    provider_ref: Mapped[str | None] = mapped_column(Text, nullable=True)
    reason_code: Mapped[str | None] = mapped_column(Text, nullable=True)
    total_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    alloc_a_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    alloc_b_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    recovery_cents: Mapped[int] = mapped_column(BigInteger, nullable=False, server_default="0")
    ts_ms: Mapped[int] = mapped_column(BigInteger, nullable=False)
    mcc: Mapped[str] = mapped_column(Text, nullable=False)
    merchant_ref: Mapped[str] = mapped_column(Text, nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class LedgerEntryModel(Base):
    __tablename__ = "ledger_entries"

    entry_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tx_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("payment_transactions.tx_id"), nullable=False)
    account: Mapped[str] = mapped_column(Text, nullable=False)
    direction: Mapped[str] = mapped_column(Text, nullable=False)
    amount_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    event_type: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class DebtRecordModel(Base):
    __tablename__ = "debt_records"

    debt_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[str] = mapped_column(Text, ForeignKey("users.user_id"), nullable=False)
    origin_tx_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("payment_transactions.tx_id"), nullable=False)
    amount_outstanding: Mapped[int] = mapped_column(BigInteger, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False)
    recovery_tx_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class AccountModel(Base):
    __tablename__ = "accounts"

    account_code: Mapped[str] = mapped_column(Text, primary_key=True)
    account_type: Mapped[str] = mapped_column(Text, nullable=False)


class PaymentBundleModel(Base):
    __tablename__ = "payment_bundles"

    bundle_id: Mapped[str] = mapped_column(Text, primary_key=True)
    payload_hash: Mapped[str] = mapped_column(Text, nullable=False)
    user_id: Mapped[str] = mapped_column(Text, nullable=False)
    operator_id: Mapped[str] = mapped_column(Text, nullable=False)
    insurance_partner_id: Mapped[str] = mapped_column(Text, nullable=False)
    bps: Mapped[int] = mapped_column(Integer, nullable=False)
    amount_total_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    amount_merchant_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    amount_fund_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    state: Mapped[str] = mapped_column(Text, nullable=False)
    provider_payment_id: Mapped[str | None] = mapped_column(Text, nullable=True, unique=True)
    provider_status: Mapped[str | None] = mapped_column(Text, nullable=True)
    decision_trace_id: Mapped[str] = mapped_column(Text, nullable=False)
    posting_group_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    posted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    suspense_flag: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=expression.false())
    error_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    provider_status_observed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    timeout_deadline_ms: Mapped[int] = mapped_column(BigInteger, nullable=False)
    cutoff_ms: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    recon_attempts: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    recon_exhausted: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=expression.false())
    timeout_final: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=expression.false())


class BundleLedgerEntryModel(Base):
    __tablename__ = "bundle_ledger_entries"
    __table_args__ = (
        UniqueConstraint("bundle_id", "seq_no", name="uq_bundle_ledger_entries_seq"),
        CheckConstraint("dr_cents >= 0", name="ck_bundle_entries_dr_nonneg"),
        CheckConstraint("cr_cents >= 0", name="ck_bundle_entries_cr_nonneg"),
        CheckConstraint("NOT (dr_cents > 0 AND cr_cents > 0)", name="ck_bundle_entries_one_side"),
    )

    entry_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    bundle_id: Mapped[str] = mapped_column(Text, ForeignKey("payment_bundles.bundle_id"), nullable=False)
    seq_no: Mapped[int] = mapped_column(Integer, nullable=False)
    posting_group_id: Mapped[str] = mapped_column(Text, nullable=False)
    account_code: Mapped[str] = mapped_column(Text, nullable=False)
    dr_cents: Mapped[int] = mapped_column(BigInteger, nullable=False, server_default="0")
    cr_cents: Mapped[int] = mapped_column(BigInteger, nullable=False, server_default="0")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class ProviderStatusEventModel(Base):
    __tablename__ = "provider_status_events"
    __table_args__ = (
        UniqueConstraint("provider_payment_id", "provider_event_id", name="uq_provider_event_id"),
        UniqueConstraint("bundle_id", "provider_status", "observed_at", name="uq_provider_event_fallback"),
    )

    event_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    bundle_id: Mapped[str] = mapped_column(Text, ForeignKey("payment_bundles.bundle_id"), nullable=False)
    provider_payment_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    provider_event_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    provider_status: Mapped[str] = mapped_column(Text, nullable=False)
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    raw_payload: Mapped[dict[str, Any] | None] = mapped_column(_jsonb(), nullable=True)


class ReconciliationJobRunModel(Base):
    __tablename__ = "reconciliation_job_runs"

    run_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    bundle_id: Mapped[str] = mapped_column(Text, ForeignKey("payment_bundles.bundle_id"), nullable=False)
    attempt_no: Mapped[int] = mapped_column(Integer, nullable=False)
    scheduled_for: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    outcome: Mapped[str | None] = mapped_column(Text, nullable=True)


class DecisionModel(Base):
    __tablename__ = "decisions"

    decision_trace_id: Mapped[str] = mapped_column(Text, primary_key=True)
    bundle_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    user_id: Mapped[str] = mapped_column(Text, nullable=False)
    decision: Mapped[str] = mapped_column(Text, nullable=False)
    reason_code: Mapped[str] = mapped_column(Text, nullable=False)
    evaluated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    features_json: Mapped[dict[str, Any]] = mapped_column(_jsonb(), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class EscalationCaseModel(Base):
    __tablename__ = "escalation_cases"

    case_id: Mapped[str] = mapped_column(Text, primary_key=True)
    bundle_id: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    case_type: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False)
    opened_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    owner: Mapped[str | None] = mapped_column(Text, nullable=True)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    details_json: Mapped[dict[str, Any]] = mapped_column(_jsonb(), nullable=False)
    resolution_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class BehavioralEvent(Base):
    __tablename__ = "behavioral_events"

    event_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[str] = mapped_column(Text, ForeignKey("users.user_id"), nullable=False)
    ts_ms: Mapped[int] = mapped_column(BigInteger, nullable=False)
    amount_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    mcc: Mapped[str] = mapped_column(Text, nullable=False)
    merchant_ref: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class CompensationRecord(Base):
    __tablename__ = "compensation_records"

    comp_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[str] = mapped_column(Text, ForeignKey("users.user_id"), nullable=False)
    missing_b_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
