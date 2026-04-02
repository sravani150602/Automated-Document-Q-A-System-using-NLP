from .config import get_settings
from .conversation import get_recent_messages, save_message
from .openai_client import get_openai_client
from .retrieval import search_similar_chunks


SYSTEM_PROMPT = (
    "You are a document question answering assistant. "
    "Answer only from the supplied context. "
    "If the context is insufficient, say that clearly. "
    "Do not fabricate facts. "
    "Keep answers concise but helpful."
)


def answer_question(question: str, session_id: str, top_k: int | None = None) -> dict:
    settings = get_settings()
    chosen_top_k = top_k or settings.top_k
    source_chunks = search_similar_chunks(question, chosen_top_k)
    limited_sources = source_chunks[: settings.max_context_chunks]

    context = "\n\n".join(
        [
            f"Source {idx + 1} | File: {item['filename']} | Chunk ID: {item['chunk_id']}\n{item['content']}"
            for idx, item in enumerate(limited_sources)
        ]
    )

    history = get_recent_messages(session_id)
    history_lines = "\n".join([f"{item['role']}: {item['message']}" for item in history])

    user_prompt = (
        f"Conversation history:\n{history_lines or 'No previous messages.'}\n\n"
        f"Retrieved context:\n{context or 'No relevant context found.'}\n\n"
        f"Question: {question}\n\n"
        "Answer with a short response and reference the file names used in the answer."
    )

    client = get_openai_client()
    response = client.responses.create(
        model=settings.openai_chat_model,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
    )
    answer = response.output_text.strip()

    save_message(session_id, "user", question)
    save_message(session_id, "assistant", answer)

    return {"answer": answer, "sources": limited_sources}
