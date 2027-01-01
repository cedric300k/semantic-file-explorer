from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
embedding_model: SentenceTransformer | None = None


def get_embedding_model() -> SentenceTransformer:
    global embedding_model

    if embedding_model is None:
        embedding_model = SentenceTransformer(MODEL_NAME)

    return embedding_model


def generate_embeddings(text: str | list[str]) -> list[list[float]]:
    model = get_embedding_model()
    embeddings = model.encode(text, convert_to_numpy=True)

    if isinstance(text, str):
        return [embeddings.tolist()]

    return embeddings.tolist()
