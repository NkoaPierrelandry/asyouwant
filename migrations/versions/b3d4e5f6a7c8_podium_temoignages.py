"""ajout du podium et des témoignages (v4)

Revision ID: b3d4e5f6a7c8
Revises: a1b2c3d4e5f6
Create Date: 2026-12-15

Ajoute :
- products.rank_score : score de classement (podium des meilleurs modèles) ;
- testimonials : table des témoignages clients modérés.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "b3d4e5f6a7c8"
down_revision: Union[str, None] = "a1b2c3d4e5f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Batch mode : opérationnel sur PostgreSQL comme sur SQLite
    # (SQLite ne supporte pas ALTER TABLE ADD CONSTRAINT directement).
    with op.batch_alter_table("products") as batch_op:
        batch_op.add_column(
            sa.Column(
                "rank_score",
                sa.Integer(),
                nullable=False,
                server_default="0",
            )
        )
        batch_op.create_check_constraint(
            "ck_products_rank_score", "rank_score >= 0 AND rank_score <= 100"
        )

    op.create_table(
        "testimonials",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("author_name", sa.String(length=120), nullable=False),
        sa.Column("author_role", sa.String(length=160), nullable=True),
        sa.Column("quote", sa.Text(), nullable=False),
        sa.Column("rating", sa.Integer(), nullable=False, server_default="5"),
        sa.Column("is_published", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("position", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_testimonials")),
        sa.CheckConstraint("rating >= 1 AND rating <= 5", name=op.f("ck_testimonials_rating")),
    )


def downgrade() -> None:
    op.drop_table("testimonials")
    with op.batch_alter_table("products") as batch_op:
        batch_op.drop_constraint("ck_products_rank_score", type_="check")
        batch_op.drop_column("rank_score")
