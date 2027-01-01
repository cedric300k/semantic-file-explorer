from pathlib import Path
import pymupdf
import pytesseract
from docx import Document
from faster_whisper import WhisperModel
from PIL import Image


def get_whisper_model() -> WhisperModel:
    """Loads the Whisper model once and remembers it for future calls."""
    return WhisperModel("tiny", device="cpu", compute_type="int8")


def transcribe_audio(path: Path) -> str:
    """Transcribes an audio file and returns the combined text."""
    model = get_whisper_model()
    segments, _ = model.transcribe(str(path))

    sentences = []
    for segment in segments:
        clean_text = segment.text.strip()
        sentences.append(clean_text)

    return " ".join(sentences)


def extract_text(file_path: str) -> str | None:
    """Extracts text from documents, images, and audio files."""
    path = Path(file_path)
    extension = path.suffix.lower()

    if not path.is_file():
        return None

    try:
        # 1. Plain text files
        if extension in {".txt", ".md", ".html", ".csv"}:
            return path.read_text(encoding="utf-8", errors="replace")

        # 2. PDF files
        if extension == ".pdf":
            pages = []
            with pymupdf.open(path) as document:
                for page in document:
                    pages.append(page.get_text())
            return "\n".join(pages)

        # 3. Word documents
        if extension == ".docx":
            document = Document(path)
            paragraphs = []
            for paragraph in document.paragraphs:
                paragraphs.append(paragraph.text)
            return "\n".join(paragraphs)

        # 4. Image files (OCR)
        if extension in {".jpg", ".jpeg", ".png"}:
            with Image.open(path) as image:
                return pytesseract.image_to_string(image)

        # 5. Audio files
        if extension in {".wav", ".mp3"}:
            return transcribe_audio(path)

    except Exception as error:
        print(f"Could not extract text from {path}: {error}")

    return None