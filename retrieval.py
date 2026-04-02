import json
import math

from .config import get_settings
from .database import get_connection
from .openai_client import get_openai_client


def embed_texts(texts: list[str]) -> list[list[float]]:
    settings = get_settings()
    client = get_openai_client()
    response = client.embeddings.create(model=settings.openai_embedding_model, input=texts)
    return [item.embedding for item in response.data]


def cosine_similarity(vec1: list[float], vec2: list[float]) -> float:
    dot = sum(a * b for a, b in zip(vec1, vec2))
    norm1 = math.sqrt(sum(a * a for a in vec1))
    norm2 = math.sqrt(sum(b * b for b in vec2))
    if not norm1 or not norm2:
        return 0.0
    return dot / (norm1 * norm2)


def save_document(filename: str, content_type: str | None, content: str, chunks: list[str]) -> int:
    embeddings = embed_texts(chunks)
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO documents(filename, content_type, content) VALUES(?,?,?)",
        (filename, content_type, content),
    )
    document_id = cur.lastrowid
    cur.executemany(
        "INSERT INTO chunks(document_id, chunk_index, content, embedding) VALUES(?,?,?,?)",
        [
            (document_id, idx, chunk, json.dumps(embedding))
            for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings))
        ],
    )
    conn.commit()
    conn.close()
    return int(document_id)


def list_documents() -> list[dict]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, filename, content_type, created_at FROM documents ORDER BY created_at DESC"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def search_similar_chunks(question: str, top_k: int) -> list[dict]:
    question_embedding = embed_texts([question])[0]
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT c.id AS chunk_id, c.document_id, c.content, c.embedding, d.filename
        FROM chunks c
        JOIN documents d ON d.id = c.document_id
        """
    ).fetchall()
    conn.close()

    scored = []
    for row in rows:
        embedding = json.loads(row["embedding"])
        score = cosine_similarity(question_embedding, embedding)
        scored.append(
            {
                "chunk_id": row["chunk_id"],
                "document_id": row["document_id"],
                "filename": row["filename"],
                "content": row["content"],
                "score": round(score, 4),
            }
        )
    scored.sort(key=lambda item: item["score"], reverse=True)
    return scored[:top_k]
