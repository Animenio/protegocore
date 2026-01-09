from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "accounts",
        sa.Column("account_code", sa.Text(), primary_key=True),
        sa.Column("account_type", sa.Text(), nullable=False),
    )

    op.create_table(
        "payment_bundles",
        sa.Column("bundle_id", sa.Text(), primary_key=True),
        sa.Column("payload_hash", sa.Text(), nullable=False),
        sa.Column("user_id", sa.Text(), nullable=False),
        sa.Column("operator_id", sa.Text(), nullable=False),
        sa.Column("insurance_partner_id", sa.Text(), nullable=False),
        sa.Column("bps", sa.Integer(), nullable=False),
        sa.Column("amount_total_cents", sa.BigInteger(), nullable=False),
        sa.Column("amount_merchant_cents", sa.BigInteger(), nullable=False),
        sa.Column("amount_fund_cents", sa.BigInteger(), nullable=False),
        sa.Column("state", sa.Text(), nullable=False),
        sa.Column("provider_payment_id", sa.Text(), nullable=True, unique=True),
        sa.Column("provider_status", sa.Text(), nullable=True),
        sa.Column("decision_trace_id", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("timeout_deadline_ms", sa.BigInteger(), nullable=False),
        sa.Column("cutoff_ms", sa.BigInteger(), nullable=True),
        sa.Column("recon_attempts", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("recon_exhausted", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("timeout_final", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )

    op.create_table(
        "bundle_ledger_entries",
        sa.Column("entry_id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("bundle_id", sa.Text(), sa.ForeignKey("payment_bundles.bundle_id"), nullable=False),
        sa.Column("seq_no", sa.Integer(), nullable=False),
        sa.Column("posting_group_id", sa.Text(), nullable=False),
        sa.Column("account_code", sa.Text(), nullable=False),
        sa.Column("dr_cents", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("cr_cents", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.UniqueConstraint("bundle_id", "seq_no", name="uq_bundle_ledger_entries_seq"),
        sa.CheckConstraint("dr_cents >= 0", name="ck_bundle_entries_dr_nonneg"),
        sa.CheckConstraint("cr_cents >= 0", name="ck_bundle_entries_cr_nonneg"),
        sa.CheckConstraint("NOT (dr_cents > 0 AND cr_cents > 0)", name="ck_bundle_entries_one_side"),
    )

    op.create_table(
        "provider_status_events",
        sa.Column("event_id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("bundle_id", sa.Text(), sa.ForeignKey("payment_bundles.bundle_id"), nullable=False),
        sa.Column("provider_payment_id", sa.Text(), nullable=True),
        sa.Column("provider_event_id", sa.Text(), nullable=True),
        sa.Column("provider_status", sa.Text(), nullable=False),
        sa.Column("observed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("raw_payload", postgresql.JSONB(), nullable=True),
        sa.UniqueConstraint("provider_payment_id", "provider_event_id", name="uq_provider_event_id"),
        sa.UniqueConstraint("bundle_id", "provider_status", "observed_at", name="uq_provider_event_fallback"),
    )

    op.create_table(
        "reconciliation_job_runs",
        sa.Column("run_id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("bundle_id", sa.Text(), sa.ForeignKey("payment_bundles.bundle_id"), nullable=False),
        sa.Column("attempt_no", sa.Integer(), nullable=False),
        sa.Column("scheduled_for", sa.DateTime(timezone=True), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("outcome", sa.Text(), nullable=True),
    )

    op.bulk_insert(
        sa.table(
            "accounts",
            sa.column("account_code", sa.Text()),
            sa.column("account_type", sa.Text()),
        ),
        [
            {"account_code": "OMNIBUS_CASH", "account_type": "ASSET"},
            {"account_code": "CUSTOMER_FUNDS_IN_TRANSIT", "account_type": "LIABILITY"},
            {"account_code": "MERCHANT_PAYABLE", "account_type": "LIABILITY"},
            {"account_code": "FUND_PAYABLE", "account_type": "LIABILITY"},
        ],
    )


def downgrade() -> None:
    op.drop_table("reconciliation_job_runs")
    op.drop_table("provider_status_events")
    op.drop_table("bundle_ledger_entries")
    op.drop_table("payment_bundles")
    op.drop_table("accounts")
