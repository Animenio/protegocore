from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("payment_bundles", sa.Column("posting_group_id", sa.Text(), nullable=True))
    op.add_column("payment_bundles", sa.Column("posted_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("payment_bundles", sa.Column("provider_status_observed_at", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    op.drop_column("payment_bundles", "provider_status_observed_at")
    op.drop_column("payment_bundles", "posted_at")
    op.drop_column("payment_bundles", "posting_group_id")
