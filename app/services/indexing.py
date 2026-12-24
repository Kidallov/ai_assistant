from typing import Generator

from app.ai.embedding import EmbeddingTaskType, embed
from app.db.session import SessionLocal
from itertools import batched  # лениво разбивает итерируемый объект на кортежи длиной n
from langchain_text_splitters import RecursiveCharacterTextSplitter
from collections import Counter
from app.repositories.chunks import (
    get_existing_documents,
    rename_chunk,
    upsert_chunks,
)
from app.settings import BASE_DIR, settings

splitter = RecursiveCharacterTextSplitter(
    chunk_size=settings.chunk_size,
    chunk_overlap=settings.chunk_overlap,
)


def index_documents(*, force: bool = False) -> int:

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

    active = {name: text for name, text in current.items() if text.strip()}

    pending, renamed, missing = plan_changes(existing, active)

    # Принудительно переиндексируем
    if force:
        pending = sorted(active)

    # Нашли пустые файлы, добавили их на обработку и исключили из списка отсутствующих.
    empty_files = missing & current.keys()

    pending.extend(empty_files)
    missing -= empty_files

    if missing:
        print("Missing files:", sorted(missing))

    if not pending and not renamed:
        return 0

    chunks = prepare_chunks(current, pending)

    with SessionLocal.begin() as db:
        for old_name, new_name in renamed.items():
            rename_chunk(db, old_name, new_name)

        for name in pending:
            upsert_chunks(db, name, current[name], chunks[name])

    return len(set(pending) | set(renamed.values()))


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


# Функция для деления на chunks
def prepare_chunks(
    current: dict[str, str], pending: list[str]
) -> dict[str, list[dict]]:

    chunks = {name: [] for name in pending}

    def generate_parts() -> Generator[tuple[str, int, str]]:
        for name in pending:
            for index, text in enumerate(splitter.split_text(current[name])):
                yield name, index, text

    for batch in batched(generate_parts(), 25):
        vectors = embed(
            [text for _, _, text in batch],
            task_type=EmbeddingTaskType.RETRIEVAL_DOCUMENT,
        )

        for (name, index, text), vector in zip(batch, vectors, strict=True):
            chunks[name].append(
                {
                    "chunk_index": index,
                    "content": text,
                    "embedding": vector,
                }
            )

    return chunks
