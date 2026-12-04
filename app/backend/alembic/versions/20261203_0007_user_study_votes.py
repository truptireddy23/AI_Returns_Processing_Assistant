"""User study votes: anonymous side-by-side comparisons of two systems' write-ups
(app/user_study).

Revision ID: 0007
Revises: 0006
Create Date: 2026-12-03 20:03:50.091657

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0007"
down_revision: str | None = "0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _enum(name: str, *values: str) -> sa.Enum:
    return sa.Enum(*values, name=name, native_enum=False, create_constraint=True, length=32)


def upgrade() -> None:
    """Upgrade schema."""
    systems = ("qwen", "gpt_oss", "single")
    op.create_table(
        "user_study_votes",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("participant_id", sa.UUID(), nullable=False),
        sa.Column("case_id", sa.String(length=64), nullable=False),
        sa.Column("system_a", _enum("study_system_a", *systems), nullable=False),
        sa.Column("system_b", _enum("study_system_b", *systems), nullable=False),
        sa.Column("better", _enum("study_better", "a", "b", "tie", "both_bad"), nullable=False),
        sa.Column("trust", _enum("study_trust", "a", "b", "tie", "neither"), nullable=False),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("elapsed_ms", sa.Integer(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "system_a <> system_b", name=op.f("ck_user_study_votes_different_systems")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_user_study_votes")),
        sa.UniqueConstraint(
            "participant_id", "case_id", name=op.f("uq_user_study_votes_participant_id")
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("user_study_votes")
