from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("payment_bundles", sa.Column("suspense_flag", sa.Boolean(), nullable=False, server_default=sa.text("false")))
    op.add_column("payment_bundles", sa.Column("error_reason", sa.Text(), nullable=True))

    op.create_table(
        "escalation_cases",
        sa.Column("case_id", sa.Text(), primary_key=True),
        sa.Column("bundle_id", sa.Text(), nullable=False, unique=True),
        sa.Column("case_type", sa.Text(), nullable=False),
        sa.Column("severity", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("opened_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("owner", sa.Text(), nullable=True),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("details_json", postgresql.JSONB(), nullable=False),
        sa.Column("resolution_notes", sa.Text(), nullable=True),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
    )

    op.execute(
        "INSERT INTO accounts (account_code, account_type) VALUES ('SUSPENSE_INVESTIGATION', 'LIABILITY') "
        "ON CONFLICT (account_code) DO NOTHING"
    )


def downgrade() -> None:
    op.drop_table("escalation_cases")
    op.drop_column("payment_bundles", "error_reason")
    op.drop_column("payment_bundles", "suspense_flag")
