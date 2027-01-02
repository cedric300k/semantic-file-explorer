import re


def split_sentences(text: str) -> list[str]:
    """Split text into sentences while preserving sentence punctuation."""
    text = " ".join(text.strip().split())
    if not text:
        return []

    sentences = re.split(r"(?<=[.!?])\s+", text)
    return [sentence.strip() for sentence in sentences if sentence.strip()]


def chunk_by_sentences(
    text: str,
    target_size: int = 300,
    overlap_sentences: int = 1,
) -> list[str]:
    """Combine complete sentences until each chunk reaches the target size."""
    sentences = split_sentences(text)
    if not sentences:
        return []

    if overlap_sentences < 0:
        raise ValueError("overlap_sentences cannot be negative")

    chunks = []
    start = 0

    while start < len(sentences):
        current_sentences = []
        current_length = 0

        for index in range(start, len(sentences)):
            sentence = sentences[index]
            separator_length = 1 if current_sentences else 0

            if current_sentences and current_length + separator_length + len(sentence) > target_size:
                break

            current_sentences.append(sentence)
            current_length += separator_length + len(sentence)

        chunk = " ".join(current_sentences)
        if chunk:
            chunks.append(chunk)

        consumed = len(current_sentences)
        if consumed == 0:
            break

        end = start + consumed
        if end >= len(sentences):
            break

        start = max(start + 1, end - overlap_sentences)

    return chunks
