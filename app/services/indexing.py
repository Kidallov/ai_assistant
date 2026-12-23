from app.ai.embedding import EmbeddingTaskType, embed
from app.db.session import SessionLocal
from collections import Counter
from app.repositories.chunks import (
    get_existing_documents,
    rename_chunk,
    upsert_chunks,
)
from app.settings import BASE_DIR


def index_documents() -> int:

    docs_dir = BASE_DIR / "data" / "docs"

    if not docs_dir.is_dir():
        raise FileNotFoundError(docs_dir)

    current = {
        path.name: path.read_text(encoding="utf-8")
        for path in sorted(docs_dir.glob("*.md"))
        if path.is_file()
    }

    with SessionLocal() as db:
        existing = get_existing_documents(db)

    pending, renamed, missing = plan_changes(existing, current)

    if missing:
        print("Missing files:", sorted(missing))

    if not pending and not renamed:
        return 0

    documents = []

    if pending:
        embeddings = embed(
            [current[name] for name in pending],
            task_type=EmbeddingTaskType.RETRIEVAL_DOCUMENT,
        )

        documents = [
            {
                "source": name,
                "content": current[name],
                "embedding": vector,
            }
            for name, vector in zip(pending, embeddings, strict=True)
        ]

    with SessionLocal.begin() as db:
        for old_name, new_name in renamed.items():
            rename_chunk(db, old_name, new_name)

        upsert_chunks(db, documents)

    return len(documents) + len(renamed)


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

    return sorted(added | modified), renamed, removed
