from .database import get_connection


def save_message(session_id: str, role: str, message: str) -> None:
    conn = get_connection()
    conn.execute(
        "INSERT INTO conversations(session_id, role, message) VALUES(?,?,?)",
        (session_id, role, message),
    )
    conn.commit()
    conn.close()


def get_recent_messages(session_id: str, limit: int = 6) -> list[dict]:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT role, message
        FROM conversations
        WHERE session_id = ?
        ORDER BY id DESC
        LIMIT ?
        """,
        (session_id, limit),
    ).fetchall()
    conn.close()
    return [dict(row) for row in reversed(rows)]
