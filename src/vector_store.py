from pathlib import Path

import chromadb
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.chunks import chunk_by_sentences
from src.database import FileRecord
from src.embeddings import generate_embeddings


COLLECTION_NAME = "file_chunks"


def get_vector_store():
    data_directory = Path(__file__).resolve().parent.parent / "chroma_data"

    client = chromadb.PersistentClient(path=str(data_directory))

    collection = client.get_or_create_collection(name=COLLECTION_NAME)

    return collection


def add_chunks(
    file_path: str,
    file_name: str,
    media_type: str,
    chunks: list[str],
) -> int:

    if not chunks:
        return 0

    collection = get_vector_store()

    ids = []

    for index in range(len(chunks)):
        chunk_id = f"{file_path}:{index}"
        ids.append(chunk_id)

    embeddings = generate_embeddings(chunks)

    metadatas = []

    for index in range(len(chunks)):
        metadata = {
            "file_path": file_path,
            "file_name": file_name,
            "media_type": media_type,
            "chunk_index": index,
        }

        metadatas.append(metadata)

    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=chunks,
        metadatas=metadatas,
    )

    return len(chunks)


def rebuild_vector_index(engine) -> int:
    """Rebuild Chroma from the extracted text currently stored in SQLite."""
    collection = get_vector_store()

    # Rebuilding removes chunks for deleted files and replaces chunks for changed files.
    existing = collection.get(include=[])
    existing_ids = existing["ids"]
    if existing_ids:
        collection.delete(ids=existing_ids)

    indexed_chunk_count = 0

    with Session(engine) as session:
        records = session.scalars(
            select(FileRecord).where(FileRecord.extracted_text.is_not(None))
        ).all()

        for record in records:
            chunks = chunk_by_sentences(record.extracted_text)
            indexed_chunk_count += add_chunks(
                file_path=record.file_path,
                file_name=record.file_name,
                media_type=record.media_type,
                chunks=chunks,
            )

    return indexed_chunk_count


def search_semantic(query: str, result_count: int = 5) -> list[list[str]]:
    """Return file-oriented results for the closest matching text chunks."""
    query = query.strip()

    if not query:
        return []

    collection = get_vector_store()

    if collection.count() == 0:
        return []

    query_embedding = generate_embeddings(query)[0]

    response = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(result_count * 2, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    documents = response["documents"][0]
    metadatas = response["metadatas"][0]
    distances = response["distances"][0]

    results = []
    seen_file_paths = set()

    for document, metadata, distance in zip(documents, metadatas, distances):
        file_path = metadata["file_path"]

        # Chroma uses distance, so smaller values are better. Weak matches are omitted.
        if distance > 1.35:
            continue

        # Show one result per file, using the closest matching chunk as its preview.
        if file_path in seen_file_paths:
            continue

        seen_file_paths.add(file_path)

        preview = document.strip()
        if len(preview) > 240:
            preview = preview[:240].rstrip() + "..."

        results.append([
            metadata["file_name"],
            metadata["media_type"],
            file_path,
            preview,
        ])

        if len(results) >= result_count:
            break

    return results
