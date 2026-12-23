from app.services.indexing import index_documents


def main() -> None:
    count = index_documents()

    if count:
        print(f"Indexed documents: {count}")
    else:
        print("All documents are up to date.")


if __name__ == "__main__":
    main()
