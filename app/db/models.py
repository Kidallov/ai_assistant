from pgvector.sqlalchemy import Vector
from sqlalchemy import Text, ForeignKey, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase
from app.settings import settings


class Base(DeclarativeBase):
    pass


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    content: Mapped[str] = mapped_column(Text)


class Chunk(Base):
    __tablename__ = "chunks"

    __table_args__ = (
        # Unique (document_id, chunk_index)
        UniqueConstraint("document_id", "chunk_index", name="uq_chunk_document_index"),
        # chunk_index must >= 0
        CheckConstraint(
            "chunk_index >= 0",
            name="ck_chunks_index_non_negative",
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(ForeignKey("documents.id"))
    chunk_index: Mapped[int]
    content: Mapped[str] = mapped_column(Text)
    embedding: Mapped[list[float]] = mapped_column(
        Vector(settings.embedding_dimensions)
    )
