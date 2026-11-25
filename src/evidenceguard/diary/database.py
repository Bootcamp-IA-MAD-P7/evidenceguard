import sqlite3
from pathlib import Path

DB_PATH = Path("data") / "evidenceguard.db"

def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

MESSAGES_TABLE = """
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""
INCIDENTS_TABLE = """
CREATE TABLE IF NOT EXISTS incidents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_date TEXT NOT NULL,
    description TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""
EVIDENCE_TABLE = """
CREATE TABLE IF NOT EXISTS evidence (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    incident_id INTEGER NOT NULL REFERENCES incidents (id) ON DELETE CASCADE,
    media_type TEXT NOT NULL CHECK (media_type IN ('audio', 'video', 'image')),
    drive_url TEXT,
    sha256 TEXT,
    transcript TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""
def init_db() -> None:
    connection = get_connection()
    connection.execute(MESSAGES_TABLE)
    connection.execute(INCIDENTS_TABLE)
    connection.execute(EVIDENCE_TABLE)
    connection.commit()
    connection.close()

def save_message(role: str, content: str) -> int:
    """Store one chat message and return its id."""
    connection = get_connection()
    cursor = connection.execute(
        "INSERT INTO messages (role, content) VALUES (?, ?)",
        (role, content),
    )
    connection.commit()
    message_id = cursor.lastrowid
    connection.close()
    return message_id


def get_messages(limit: int = 50) -> list[dict[str, str]]:
    """Return the last `limit` messages in chronological order."""
    connection = get_connection()
    rows = connection.execute(
        "SELECT role, content FROM ("
        "SELECT id, role, content FROM messages ORDER BY id DESC LIMIT ?"
        ") ORDER BY id ASC",
        (limit,),
    ).fetchall()
    connection.close()
    return [{"role": role, "content": content} for role, content in rows]   