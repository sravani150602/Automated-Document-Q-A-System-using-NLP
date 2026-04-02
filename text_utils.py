import re
from pathlib import Path

from pypdf import PdfReader


def read_file_content(file_path: str, content_type: str | None = None) -> str:
    suffix = Path(file_path).suffix.lower()
    if suffix == ".pdf" or content_type == "application/pdf":
        reader = PdfReader(file_path)
        return "\n".join((page.extract_text() or "") for page in reader.pages).strip()
    return Path(file_path).read_text(encoding="utf-8", errors="ignore")


def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def chunk_text(text: str, chunk_size: int, chunk_overlap: int) -> list[str]:
    text = clean_text(text)
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start = max(end - chunk_overlap, start + 1)
    return chunks
