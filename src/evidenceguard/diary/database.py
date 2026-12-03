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


def get_messages_with_dates(limit: int = 50) -> list[dict[str, str]]:
    """Return the last `limit` messages with their local creation time."""
    connection = get_connection()
    try:
        rows = connection.execute(
            "SELECT role, content, created_at FROM ("
            "SELECT id, role, content, "
            "datetime(created_at, 'localtime') AS created_at "
            "FROM messages ORDER BY id DESC LIMIT ?"
            ") ORDER BY id ASC",
            (limit,),
        ).fetchall()
    finally:
        connection.close()
    return [dict(row) for row in rows]


def save_incident(event_date: str, description: str) -> int:
    """Store one incident and return its id.

    event_date uses the format YYYY-MM-DD, which sorts chronologically.
    """
    connection = get_connection()
    cursor = connection.execute(
        "INSERT INTO incidents (event_date, description) VALUES (?, ?)",
        (event_date, description),
    )
    connection.commit()
    incident_id = cursor.lastrowid
    connection.close()
    return incident_id


def get_incidents() -> list[dict[str, str]]:
    """Return all incidents ordered by the date they happened."""
    connection = get_connection()
    rows = connection.execute(
        "SELECT id, event_date, description FROM incidents "
        "ORDER BY event_date ASC, id ASC"
    ).fetchall()
    connection.close()
    return [
        {"id": id_, "event_date": event_date, "description": description}
        for id_, event_date, description in rows
    ]


def save_evidence(
    incident_id: int,
    media_type: str,
    drive_url: str | None = None,
    sha256: str | None = None,
    transcript: str | None = None,
) -> int:
    """Store one piece of evidence linked to an incident and return its id.

    Raises sqlite3.IntegrityError if the incident does not exist or if
    media_type is not 'audio', 'video' or 'image'.
    """
    connection = get_connection()
    try:
        cursor = connection.execute(
            "INSERT INTO evidence "
            "(incident_id, media_type, drive_url, sha256, transcript) "
            "VALUES (?, ?, ?, ?, ?)",
            (incident_id, media_type, drive_url, sha256, transcript),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def get_evidence(incident_id: int) -> list[dict]:
    """Return all evidence linked to one incident, oldest first."""
    connection = get_connection()
    try:
        rows = connection.execute(
            "SELECT id, incident_id, media_type, drive_url, sha256, transcript "
            "FROM evidence WHERE incident_id = ? ORDER BY id ASC",
            (incident_id,),
        ).fetchall()
    finally:
        connection.close()
    return [dict(row) for row in rows]