from sqlalchemy import REAL, Engine, String, Text, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from src.extractor import extract_text


class Base(DeclarativeBase):
    pass


class FileRecord(Base):
    __tablename__ = "files"

    id: Mapped[int] = mapped_column(primary_key=True)
    file_path: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    file_name: Mapped[str] = mapped_column(String, nullable=False)
    media_type: Mapped[str] = mapped_column(String, nullable=False)
    file_mtime: Mapped[float] = mapped_column(REAL, nullable=False)
    extracted_text: Mapped[str | None] = mapped_column(Text, nullable=True)


def create_database() -> Engine:
    engine = create_engine("sqlite:///semantic_files.db")
    Base.metadata.create_all(engine)
    return engine


def sync_files(engine: Engine, files_metadata: dict) -> None:
    with Session(engine) as session:
        for file_path, metadata in files_metadata.items():
            record = session.scalar(
                select(FileRecord).where(FileRecord.file_path == file_path)
            )

            if record is None:
                session.add(
                    FileRecord(
                        file_path=file_path,
                        file_name=metadata["file_name"],
                        media_type=metadata["media_type"],
                        file_mtime=metadata["file_mtime"],
                        extracted_text=metadata["extracted_text"],
                    )
                )
                continue

            if record.file_mtime != metadata["file_mtime"]:
                record.file_name = metadata["file_name"]
                record.media_type = metadata["media_type"]
                record.file_mtime = metadata["file_mtime"]
                record.extracted_text = None
            else:
                record.file_name = metadata["file_name"]
                record.media_type = metadata["media_type"]

        session.commit()


def extract_pending_text(engine: Engine) -> int:
    processed = 0

    with Session(engine) as session:
        records = session.scalars(
            select(FileRecord).where(FileRecord.extracted_text.is_(None))
        ).all()

        for record in records:
            if record.media_type == "unknown":
                continue

            extracted = extract_text(record.file_path)
            if extracted is not None:
                record.extracted_text = extracted
                processed += 1

        session.commit()

    return processed


def search_files(engine: Engine, query: str) -> list[list[str]]:
    query = query.strip()
    if not query:
        return []

    pattern = f"%{query}%"

    with Session(engine) as session:
        records = session.scalars(
            select(FileRecord)
            .where(
                (FileRecord.file_name.ilike(pattern))
                | (FileRecord.extracted_text.ilike(pattern))
            )
            .order_by(FileRecord.file_name)
        ).all()

        results = []
        for record in records:
            preview = record.extracted_text or ""
            if len(preview) > 240:
                preview = preview[:240].rstrip() + "..."

            results.append([
                record.file_name,
                record.media_type,
                record.file_path,
                preview,
            ])

    return results
