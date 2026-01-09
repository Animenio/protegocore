from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from protegocore.adapters.storage.sqlalchemy_models import (
    DecisionModel,
    EscalationCaseModel,
    PaymentBundleModel,
    ProviderStatusEventModel,
    ReconciliationJobRunModel,
)
from protegocore.bundles.repository import PaymentBundleRepository


@dataclass(frozen=True)
class BundleAuditSnapshot:
    bundle: dict[str, Any]
    decision: dict[str, Any] | None
    provider_events: list[dict[str, Any]]
    ledger_entries: list[dict[str, Any]]
    reconciliation_runs: list[dict[str, Any]]
    escalation_case: dict[str, Any] | None


def get_bundle_audit_snapshot(session: Session, *, bundle_id: str) -> BundleAuditSnapshot:
    bundle_row = session.get(PaymentBundleModel, bundle_id)
    bundle = _model_to_dict(bundle_row) if bundle_row else {}

    decision = None
    if bundle_row and bundle_row.decision_trace_id:
        decision_row = session.get(DecisionModel, bundle_row.decision_trace_id)
        decision = _model_to_dict(decision_row) if decision_row else None

    event_stmt = select(ProviderStatusEventModel).where(ProviderStatusEventModel.bundle_id == bundle_id)
    provider_events = [_model_to_dict(row) for row in session.execute(event_stmt).scalars().all()]

    ledger_entries = []
    if bundle_row:
        repo = PaymentBundleRepository(session)
        ledger_entries = [_model_to_dict(row) for row in repo.list_ledger_entries(bundle_id)]

    recon_stmt = select(ReconciliationJobRunModel).where(ReconciliationJobRunModel.bundle_id == bundle_id)
    reconciliation_runs = [_model_to_dict(row) for row in session.execute(recon_stmt).scalars().all()]

    escalation_stmt = select(EscalationCaseModel).where(EscalationCaseModel.bundle_id == bundle_id)
    escalation_row = session.execute(escalation_stmt).scalar_one_or_none()
    escalation_case = _model_to_dict(escalation_row) if escalation_row else None

    return BundleAuditSnapshot(
        bundle=bundle,
        decision=decision,
        provider_events=provider_events,
        ledger_entries=ledger_entries,
        reconciliation_runs=reconciliation_runs,
        escalation_case=escalation_case,
    )


def _model_to_dict(row: Any) -> dict[str, Any]:
    if row is None:
        return {}
    return {column.name: getattr(row, column.name) for column in row.__table__.columns}
