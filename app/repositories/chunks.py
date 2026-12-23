from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert
from app.db.models import Chunk
from app.db.session import get_db
from sqlalchemy.orm import Session


def search_chunks(db: Session, vector: list[float], top_k: int = 3):
    distance = Chunk.embedding.cosine_distance(vector)
    stmt = select(Chunk.id, Chunk.content, distance).order_by(distance).limit(top_k)
    return db.execute(stmt).all()


def get_existing_documents(db: Session) -> dict[str, str]:
    stmt = select(Chunk.source, Chunk.content)
    return dict(db.execute(stmt).all())


def upsert_chunks(db: Session, documents: list[dict]) -> None:
    if not documents:
        return

    stmt = insert(Chunk).values(documents)

    stmt = stmt.on_conflict_do_update(
        index_elements=[Chunk.source],
        set_={
            "content": stmt.excluded.content,
            "embedding": stmt.excluded.embedding,
        },
    )

    db.execute(stmt)


def rename_chunk(db: Session, old_source: str, new_source: str) -> None:
    stmt = update(Chunk).where(Chunk.source == old_source).values(source=new_source)

    db.execute(stmt)
