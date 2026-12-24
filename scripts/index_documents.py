import argparse

from app.services.indexing import index_documents


def main(force: bool = False) -> None:
    count = index_documents(force=force)

    if count:
        print(f"Updated records: {count}")
    else:
        print("No records changed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Index knowledge base documents")

    parser.add_argument(
        "--force",
        action="store_true",
        help="Reindex all documents",
    )

    args = parser.parse_args()

    main(force=args.force)
