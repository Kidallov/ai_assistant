import argparse
from app.ai.llm import get_llm
from app.services.chat import answer
from app.services.agent import agent_answer
from app.services.knowledge import search
from app.db.session import SessionLocal
from scripts.index_documents import main as run_indexing
from collections.abc import Iterator


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AI assistant CLI")

    parser.add_argument(
        "mode",
        choices=["chat", "agent", "search", "index"],
        nargs="?",
        default="chat",
    )

    return parser.parse_args()


def questions() -> Iterator[str]:
    while True:
        try:
            question = input("Enter your question: ").strip()
        except (EOFError, KeyboardInterrupt):
            return
        if question:
            yield question


def main() -> None:

    mode = parse_args().mode

    if mode == "index":
        run_indexing()
        return

    if mode == "search":
        for question in questions():
            with SessionLocal() as db:
                results = search(db, question)

            for doc_id, content, distance in results:
                print(f"ID: {doc_id} | Distance: {distance:.4f}")
                print(content)
                print("---------------------")

        return

    llm = get_llm()

    if mode == "agent":
        # Один диалог на каждый CLI-процесс с хранением данных в оперативной памяти.
        thread_id = 1

        for question in questions():
            result = agent_answer(question, thread_id, llm)
            print(result.answer)

        return

    for question in questions():
        with SessionLocal() as db:
            result = answer(db, question, llm)
            print(result.answer)


if __name__ == "__main__":
    main()
