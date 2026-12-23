from app.ai.embedding import EmbeddingTaskType, embed
from app.db.session import SessionLocal
from collections import Counter
from app.repositories.chunks import (
    get_existing_documents,
    upsert_chunks,
)
from app.settings import BASE_DIR


def index_documents() -> int:
    documents = []
    docs_dir = BASE_DIR / "data" / "docs"
    paths = sorted(docs_dir.glob("*"))

    with SessionLocal() as db:
        existing = get_existing_documents(db)

    for path in paths:
        content = path.read_text()

        if existing.get(path.name) == content:
            continue

        documents.append({"source": path.name, "content": content})

    if not documents:
        return 0

    embeddings = embed(
        [doc["content"] for doc in documents],
        task_type=EmbeddingTaskType.RETRIEVAL_DOCUMENT,
    )

    for doc, embedding in zip(documents, embeddings, strict=True):
        doc["embedding"] = embedding

    with SessionLocal() as db:
        upsert_chunks(db, documents)
        db.commit()

    return len(documents)


def plan_changes(
    existing: dict[str, str],
    current: dict[str, str],
) -> tuple[list[str], dict[str, str], set[str]]:

    added = current.keys() - existing.keys()
    removed = existing.keys() - current.keys()

    modified = {
        name
        for name in current.keys() & existing.keys()
        if current[name] != existing[name]
    }

    old_count = Counter(existing.values())
    new_count = Counter(current.values())

    old_names = {existing[name]: name for name in removed}

    renamed = {}

    for name in added:
        text = current[name]

        if text in old_names and old_count[text] == new_count[text] == 1:
            renamed[old_names[text]] = name

    added.difference_update(renamed.values())
    removed.difference_update(renamed)

    # Возвращает че то ??
    return sorted(added | modified), renamed, removed
