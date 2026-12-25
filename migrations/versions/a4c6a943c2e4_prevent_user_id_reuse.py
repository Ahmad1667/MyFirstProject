"""Prevent user ID reuse and add authentication identifiers."""

from uuid import uuid4

import sqlalchemy as sa
from alembic import op

revision = "a4c6a943c2e4"
down_revision = "4950be6fefbb"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("auth_id", sa.String(36), nullable=True),
    )

    connection = op.get_bind()

    users = sa.table(
        "users",
        sa.column("id", sa.Integer()),
        sa.column("auth_id", sa.String(36)),
    )

    user_ids = connection.execute(
        sa.select(users.c.id)
    ).scalars().all()

    for user_id in user_ids:
        connection.execute(
            users.update()
            .where(users.c.id == user_id)
            .values(auth_id=str(uuid4()))
        )

    with op.batch_alter_table(
        "users",
        recreate="always",
        table_kwargs={"sqlite_autoincrement": True},
    ) as batch_op:
        batch_op.alter_column(
            "auth_id",
            existing_type=sa.String(36),
            nullable=False,
        )

        batch_op.create_unique_constraint(
            "uq_users_auth_id",
            ["auth_id"],
        )


def downgrade() -> None:
    raise RuntimeError(
        "Downgrade disabled to preserve authentication security."
    )
