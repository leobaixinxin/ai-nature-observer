"""Add users, login sessions, and plant ownership.

Revision ID: 0002_phase2_ownership
Revises: 0001_phase1
"""

import sqlalchemy as sa

from alembic import op

revision = "0002_phase2_ownership"
down_revision = "0001_phase1"
branch_labels = None
depends_on = None


def upgrade() -> None:
    uuid_type = sa.Uuid(as_uuid=True)
    op.create_table(
        "users",
        sa.Column("id", uuid_type, primary_key=True, nullable=False),
        sa.Column("username", sa.String(length=32), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "auth_sessions",
        sa.Column("token_hash", sa.String(length=64), primary_key=True, nullable=False),
        sa.Column("user_id", uuid_type, nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_auth_sessions_user_id", "auth_sessions", ["user_id"])
    op.add_column("plants", sa.Column("owner_id", uuid_type, nullable=True))
    op.create_foreign_key(
        "fk_plants_owner_id_users", "plants", "users", ["owner_id"], ["id"], ondelete="RESTRICT"
    )
    op.create_index("ix_plants_owner_id", "plants", ["owner_id"])


def downgrade() -> None:
    op.drop_index("ix_plants_owner_id", table_name="plants")
    op.drop_constraint("fk_plants_owner_id_users", "plants", type_="foreignkey")
    op.drop_column("plants", "owner_id")
    op.drop_index("ix_auth_sessions_user_id", table_name="auth_sessions")
    op.drop_table("auth_sessions")
    op.drop_table("users")
