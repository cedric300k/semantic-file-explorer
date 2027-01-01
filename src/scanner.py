import os
from datetime import datetime
from pathlib import Path
from typing import TypedDict
from config import FILE_TYPES

class FileMetadata(TypedDict):
    file_type: str
    file_size: int
    creation_date: str
    modification_date: str

def scan_files(directory_path: str) -> dict[str, FileMetadata]:
    """Recursively scan a directory and return metadata for every file."""
    files_metadata: dict[str, FileMetadata] = {}

    for root, _, files in os.walk(directory_path):
        for file_name in files:
            full_path = os.path.join(root, file_name)
            file_extension = Path(full_path).suffix.lower()
            stat = os.stat(full_path)

            creation_timestamp = getattr(stat, "st_birthtime", stat.st_ctime)
            creation_date = datetime.fromtimestamp(creation_timestamp).strftime("%Y-%m-%d %H:%M:%S")
            modification_date = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")

            files_metadata[full_path] = {
                "file_type": FILE_TYPES.get(file_extension, "unknown"),
                "file_size": stat.st_size,
                "creation_date": creation_date,
                "modification_date": modification_date,
            }

    return files_metadata