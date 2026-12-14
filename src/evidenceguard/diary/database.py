import sqlite3
from pathlib import Path

DB_PATH = Path("data") / "evidenceguard.db"

# Single source of truth for harassment categories.
# Used by the incidents table, the API and the frontend.
CATEGORIES = ("vecinal", "laboral", "escolar", "conduccion", "online")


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

# Built from the CATEGORIES constant, never from user input, so it is safe.
_CATEGORY_VALUES = ", ".join(f"'{category}'" for category in CATEGORIES)

INCIDENTS_TABLE = f"""
CREATE TABLE IF NOT EXISTS incidents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_date TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ({_CATEGORY_VALUES})),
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
    file_path TEXT,
    sha256 TEXT,
    transcript TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def init_db() -> None:
    """Create the tables if they do not exist yet."""
    connection = get_connection()
    try:
        connection.execute(MESSAGES_TABLE)
        connection.execute(INCIDENTS_TABLE)
        connection.execute(EVIDENCE_TABLE)
        connection.commit()
    finally:
        connection.close()


def save_message(role: str, content: str) -> int:
    """Store one chat message and return its id."""
    connection = get_connection()
    try:
        cursor = connection.execute(
            "INSERT INTO messages (role, content) VALUES (?, ?)",
            (role, content),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def get_messages(limit: int = 50) -> list[dict[str, str]]:
    """Return the last `limit` messages in chronological order."""
    connection = get_connection()
    try:
        rows = connection.execute(
            "SELECT role, content FROM ("
            "SELECT id, role, content FROM messages ORDER BY id DESC LIMIT ?"
            ") ORDER BY id ASC",
            (limit,),
        ).fetchall()
    finally:
        connection.close()
    return [dict(row) for row in rows]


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


def save_incident(event_date: str, category: str, description: str) -> int:
    """Store one incident and return its id.

    event_date uses the format YYYY-MM-DD, which sorts chronologically.
    Raises sqlite3.IntegrityError if category is not in CATEGORIES.
    """
    connection = get_connection()
    try:
        cursor = connection.execute(
            "INSERT INTO incidents (event_date, category, description) "
            "VALUES (?, ?, ?)",
            (event_date, category, description),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def get_incidents(
    start: str | None = None,
    end: str | None = None,
    category: str | None = None,
) -> list[dict[str, str]]:
    """Return incidents ordered by the date they happened.

    All filters are optional. start and end use the format YYYY-MM-DD and
    are inclusive.
    """
    conditions: list[str] = []
    params: list[str] = []
    if start is not None:
        conditions.append("event_date >= ?")
        params.append(start)
    if end is not None:
        conditions.append("event_date <= ?")
        params.append(end)
    if category is not None:
        conditions.append("category = ?")
        params.append(category)

    query = "SELECT id, event_date, category, description FROM incidents"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY event_date ASC, id ASC"

    connection = get_connection()
    try:
        rows = connection.execute(query, params).fetchall()
    finally:
        connection.close()
    return [dict(row) for row in rows]


def save_evidence(
    incident_id: int,
    media_type: str,
    drive_url: str | None = None,
    sha256: str | None = None,
    transcript: str | None = None,
    file_path: str | None = None,
) -> int:
    """Store one piece of evidence linked to an incident and return its id.

    Raises sqlite3.IntegrityError if the incident does not exist or if
    media_type is not 'audio', 'video' or 'image'.
    """
    connection = get_connection()
    try:
        cursor = connection.execute(
            "INSERT INTO evidence "
            "(incident_id, media_type, drive_url, sha256, transcript, file_path) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (incident_id, media_type, drive_url, sha256, transcript, file_path),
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
            "SELECT id, incident_id, media_type, drive_url, sha256, transcript, "
            "file_path, datetime(created_at, 'localtime') AS created_at "
            "FROM evidence WHERE incident_id = ? ORDER BY id ASC",
            (incident_id,),
        ).fetchall()
    finally:
        connection.close()
    return [dict(row) for row in rows]


def ensure_evidence_file_path() -> None:
    """Add the file_path column to databases created before it existed."""
    connection = get_connection()
    try:
        columns = [row["name"] for row in connection.execute("PRAGMA table_info(evidence)")]
        if "file_path" not in columns:
            connection.execute("ALTER TABLE evidence ADD COLUMN file_path TEXT")
            connection.commit()
    finally:
        connection.close()
