from pathlib import Path

from app.config import get_settings
from app.database import init_db
from app.retrieval import save_document
from app.text_utils import chunk_text


def main() -> None:
    settings = get_settings()
    init_db()
    sample_file = Path("sample_document.txt")
    if not sample_file.exists():
        sample_file.write_text(
            "This is a sample project document. The system uses FastAPI for the API layer, SQLite for storage, and OpenAI for embedding generation and grounded answer generation.",
            encoding="utf-8",
        )
    content = sample_file.read_text(encoding="utf-8")
    chunks = chunk_text(content, settings.chunk_size, settings.chunk_overlap)
    save_document(sample_file.name, "text/plain", content, chunks)
    print("Sample document inserted.")


if __name__ == "__main__":
    main()
