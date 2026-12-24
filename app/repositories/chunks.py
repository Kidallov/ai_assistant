from sqlalchemy import select, update, delete
from sqlalchemy.dialects.postgresql import insert
from app.db.models import Chunk, Document
from sqlalchemy.orm import Session
from app.settings import settings


def search_chunks(db: Session, vector: list[float], top_k: int = 3):
    distance = Chunk.embedding.cosine_distance(vector)
    stmt = (
        select(Chunk.id, Chunk.content, distance)
        .where(distance <= settings.max_distance)
        .order_by(distance)
        .limit(top_k)
    )
    return db.execute(stmt).all()


def get_existing_documents(db: Session) -> dict[str, str]:
    stmt = select(Document.source, Document.content)
    return dict(db.execute(stmt).all())


def upsert_chunks(db: Session, source: str, text: str, chunks: list[dict]) -> None:

    # Удаляем пустые файлы
    if not text.strip():
        doc_id = select(Document.id).where(Document.source == source).scalar_subquery()

        db.execute(delete(Chunk).where(Chunk.document_id == doc_id))

        db.execute(delete(Document).where(Document.source == source))

        return

    # Защитная проверка на пустые chunks
    if not chunks:
        raise ValueError(f"Для этого элемента не было создано фрагментов {source}")

    stmt = insert(Document).values(
        source=source,
        content=text,
    )

    stmt = stmt.on_conflict_do_update(
        index_elements=[Document.source],
        set_={"content": stmt.excluded.content},
    ).returning(Document.id)

    document_id = db.execute(stmt).scalar_one()

    db.execute(delete(Chunk).where(Chunk.document_id == document_id))

    db.add_all(Chunk(document_id=document_id, **chunk) for chunk in chunks)


def rename_chunk(db: Session, old_source: str, new_source: str) -> None:

    stmt = (
        update(Document).where(Document.source == old_source).values(source=new_source)
    )

    db.execute(stmt)
