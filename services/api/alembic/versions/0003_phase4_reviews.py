"""Record the author of each human review.

Revision ID: 0003_phase4_reviews
Revises: 0002_phase2_ownership
"""

import sqlalchemy as sa

from alembic import op

revision = "0003_phase4_reviews"
down_revision = "0002_phase2_ownership"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Existing reviews predate this feature. Their owner is the only account
    # that could have accessed the analysis through the API.
    op.add_column("human_reviews", sa.Column("reviewer_id", sa.Uuid(), nullable=True))
    op.execute(
        "UPDATE human_reviews SET reviewer_id = plants.owner_id "
        "FROM ai_analyses, observations, plants "
        "WHERE human_reviews.analysis_id = ai_analyses.id "
        "AND ai_analyses.observation_id = observations.id "
        "AND observations.plant_id = plants.id"
    )
    op.create_foreign_key(
        "fk_human_reviews_reviewer_id_users",
        "human_reviews",
        "users",
        ["reviewer_id"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.create_index(
        "ix_human_reviews_analysis_created", "human_reviews", ["analysis_id", "created_at"]
    )


def downgrade() -> None:
    op.drop_index("ix_human_reviews_analysis_created", table_name="human_reviews")
    op.drop_constraint("fk_human_reviews_reviewer_id_users", "human_reviews", type_="foreignkey")
    op.drop_column("human_reviews", "reviewer_id")
