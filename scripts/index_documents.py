from app.services.indexing import index_documents


def main() -> None:
    count = index_documents()

    if count:
        print(f"Updated records: {count}")
    else:
        print("No records changed.")


if __name__ == "__main__":
    main()
