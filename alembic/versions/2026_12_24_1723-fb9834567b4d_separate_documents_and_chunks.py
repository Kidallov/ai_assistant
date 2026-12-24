"""separate documents and chunks

Revision ID: fb9834567b4d
Revises: 28337df5d41e
Create Date: 2026-12-24 17:23:58.780176

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "fb9834567b4d"
down_revision: Union[str, Sequence[str], None] = "28337df5d41e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "documents",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("source", sa.Text(), nullable=False, unique=True),
        sa.Column("content", sa.Text(), nullable=False),
    )

    op.add_column(
        "chunks",
        sa.Column("document_id", sa.Integer(), nullable=True),
    )

    op.add_column(
        "chunks",
        sa.Column("chunk_index", sa.Integer(), nullable=True),
    )

    op.execute("""
        INSERT INTO documents (source, content)
        SELECT source, content
        FROM chunks
    """)

    op.execute("""
        UPDATE chunks AS c
        SET document_id = d.id,
            chunk_index = 0
        FROM documents AS d
        WHERE d.source = c.source
    """)

    op.alter_column("chunks", "document_id", nullable=False)
    op.alter_column("chunks", "chunk_index", nullable=False)

    op.create_foreign_key(
        "fk_chunks_document",
        "chunks",
        "documents",
        ["document_id"],
        ["id"],
    )

    op.create_unique_constraint(
        "uq_chunk_document_index",
        "chunks",
        ["document_id", "chunk_index"],
    )

    op.create_check_constraint(
        "ck_chunks_index_non_negative",
        "chunks",
        "chunk_index >= 0",
    )

    op.drop_column("chunks", "source")


def downgrade() -> None:
    op.add_column(
        "chunks",
        sa.Column("source", sa.Text(), nullable=True),
    )

    op.execute("""
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1
                FROM documents AS d
                LEFT JOIN chunks AS c
                    ON c.document_id = d.id
                WHERE c.id IS NULL
                   OR c.chunk_index <> 0
                   OR c.content <> d.content
            ) THEN
                RAISE EXCEPTION
                    'Cannot restore one full-text chunk per document';
            END IF;
        END;
        $$
    """)

    op.execute("""
        UPDATE chunks AS c
        SET source = d.source
        FROM documents AS d
        WHERE d.id = c.document_id
    """)

    op.alter_column(
        "chunks",
        "source",
        nullable=False,
    )

    op.create_unique_constraint(
        "chunks_source_key",
        "chunks",
        ["source"],
    )

    op.drop_column("chunks", "chunk_index")
    op.drop_column("chunks", "document_id")
    op.drop_table("documents")
