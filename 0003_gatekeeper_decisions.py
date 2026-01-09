from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Nota: Valuta se rimuovere queste colonne se il tuo business plan prevede solo limiti Mensili
    op.add_column("users", sa.Column("weekly_limit_cents", sa.BigInteger(), nullable=True))
    op.add_column("users", sa.Column("weekly_limit_set_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("users", sa.Column("last_limit_change_at", sa.DateTime(timezone=True), nullable=True))
    
    # Nota: cooldown_until (datetime) è ridondante rispetto a cooldown_until_ms (bigint) usato nel core
    op.add_column("users", sa.Column("cooldown_until", sa.DateTime(timezone=True), nullable=True))

    op.create_table(
        "decisions",
        sa.Column("decision_trace_id", sa.Text(), primary_key=True),
        sa.Column("bundle_id", sa.Text(), nullable=True),
        sa.Column("user_id", sa.Text(), nullable=False),
        sa.Column("decision", sa.Text(), nullable=False),
        
        # CORREZIONE QUI: nullable=True perché le transazioni approvate non hanno un reason_code
        sa.Column("reason_code", sa.Text(), nullable=True), 
        
        sa.Column("evaluated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("features_json", postgresql.JSONB(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("decisions")
    op.drop_column("users", "cooldown_until")
    op.drop_column("users", "last_limit_change_at")
    op.drop_column("users", "weekly_limit_set_at")
    op.drop_column("users", "weekly_limit_cents")
