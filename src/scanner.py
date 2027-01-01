import os
from pathlib import Path
from typing import TypedDict

from config import FILE_TYPES


MEDIA_TYPE_ALIASES = {
    "text": "document",
    "spreadsheet": "document",
    "presentation": "document",
    "document": "document",
    "image": "image",
    "audio": "audio",
}


class FileMetadata(TypedDict):
    file_name: str
    media_type: str
    file_mtime: float
    extracted_text: str | None


def scan_files(directory_path: str) -> dict[str, FileMetadata]:
    """Recursively scan a directory and return database-ready metadata."""
    files_metadata: dict[str, FileMetadata] = {}

    for root, _, files in os.walk(directory_path):
        for file_name in files:
            full_path = os.path.join(root, file_name)
            file_extension = Path(full_path).suffix.lower()
            stat = os.stat(full_path)
            file_type = FILE_TYPES.get(file_extension, "unknown")

            files_metadata[str(Path(full_path).resolve())] = {
                "file_name": file_name,
                "media_type": MEDIA_TYPE_ALIASES.get(file_type, "unknown"),
                "file_mtime": stat.st_mtime,
                "extracted_text": None,
            }

    return files_metadata
