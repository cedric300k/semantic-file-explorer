from pathlib import Path

import chromadb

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