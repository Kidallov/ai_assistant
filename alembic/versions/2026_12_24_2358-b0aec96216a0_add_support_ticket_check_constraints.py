"""add support ticket check constraints

Revision ID: b0aec96216a0
Revises: 72f21c8c49c6
Create Date: 2026-12-24 23:58:42.068365

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "b0aec96216a0"
down_revision: Union[str, Sequence[str], None] = "72f21c8c49c6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_support_ticket_thread_id_positive",
        "support_ticket",
        "thread_id > 0",
    )

    op.create_check_constraint(
        "ck_support_ticket_description_length",
        "support_ticket",
        "char_length(btrim(description)) BETWEEN 1 AND 400",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_support_ticket_description_length",
        "support_ticket",
        type_="check",
    )

    op.drop_constraint(
        "ck_support_ticket_thread_id_positive",
        "support_ticket",
        type_="check",
    )
