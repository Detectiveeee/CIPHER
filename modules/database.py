"""SQLite persistence for incidents and their audit history."""

from datetime import datetime, timezone
from contextlib import contextmanager
from pathlib import Path
import sqlite3
from typing import Iterator, Optional

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "cipher.db"
STATUSES = ("Open", "Investigating", "Resolved")
PRIORITIES = ("Low", "Medium", "High", "Critical")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@contextmanager
def _connect() -> Iterator[sqlite3.Connection]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(DATABASE_PATH), timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def initialize_database() -> None:
    """Create the database schema automatically on first application launch."""
    with _connect() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS incidents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                priority TEXT NOT NULL CHECK(priority IN ('Low','Medium','High','Critical')),
                status TEXT NOT NULL CHECK(status IN ('Open','Investigating','Resolved')),
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS incident_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                incident_id INTEGER NOT NULL REFERENCES incidents(id) ON DELETE CASCADE,
                action TEXT NOT NULL,
                details TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )


def list_incidents() -> pd.DataFrame:
    """Return incidents newest first."""
    with _connect() as connection:
        rows = connection.execute(
            "SELECT id, title, description, priority, status, created_at, updated_at "
            "FROM incidents ORDER BY created_at DESC, id DESC"
        ).fetchall()
    return pd.DataFrame([dict(row) for row in rows])


def create_incident(title: str, description: str, priority: str = "Medium") -> int:
    title = title.strip()
    description = description.strip()
    if not title or len(title) > 160:
        raise ValueError("Incident title must contain 1 to 160 characters.")
    if not description or len(description) > 4000:
        raise ValueError("Description must contain 1 to 4000 characters.")
    if priority not in PRIORITIES:
        raise ValueError("Choose a valid incident priority.")
    timestamp = _now()
    with _connect() as connection:
        cursor = connection.execute(
            "INSERT INTO incidents (title, description, priority, status, created_at, updated_at) "
            "VALUES (?, ?, ?, 'Open', ?, ?)",
            (title, description, priority, timestamp, timestamp),
        )
        incident_id = int(cursor.lastrowid)
        connection.execute(
            "INSERT INTO incident_history (incident_id, action, details, created_at) "
            "VALUES (?, 'Created', ?, ?)",
            (incident_id, "Incident created with {} priority.".format(priority), timestamp),
        )
    return incident_id


def update_incident(
    incident_id: int,
    status: Optional[str] = None,
    priority: Optional[str] = None,
) -> None:
    if status is not None and status not in STATUSES:
        raise ValueError("Choose a valid incident status.")
    if priority is not None and priority not in PRIORITIES:
        raise ValueError("Choose a valid incident priority.")
    if status is None and priority is None:
        raise ValueError("Select a status or priority change.")

    with _connect() as connection:
        current = connection.execute(
            "SELECT status, priority FROM incidents WHERE id = ?", (incident_id,)
        ).fetchone()
        if current is None:
            raise ValueError("Incident no longer exists.")
        next_status = status if status is not None else current["status"]
        next_priority = priority if priority is not None else current["priority"]
        timestamp = _now()
        connection.execute(
            "UPDATE incidents SET status = ?, priority = ?, updated_at = ? WHERE id = ?",
            (next_status, next_priority, timestamp, incident_id),
        )
        if status is not None and status != current["status"]:
            connection.execute(
                "INSERT INTO incident_history (incident_id, action, details, created_at) "
                "VALUES (?, 'Status changed', ?, ?)",
                (incident_id, "{} → {}".format(current["status"], status), timestamp),
            )
        if priority is not None and priority != current["priority"]:
            connection.execute(
                "INSERT INTO incident_history (incident_id, action, details, created_at) "
                "VALUES (?, 'Priority changed', ?, ?)",
                (incident_id, "{} → {}".format(current["priority"], priority), timestamp),
            )


def add_incident_note(incident_id: int, note: str) -> None:
    note = note.strip()
    if not note or len(note) > 2000:
        raise ValueError("A note must contain 1 to 2000 characters.")
    with _connect() as connection:
        exists = connection.execute(
            "SELECT 1 FROM incidents WHERE id = ?", (incident_id,)
        ).fetchone()
        if exists is None:
            raise ValueError("Incident no longer exists.")
        connection.execute(
            "INSERT INTO incident_history (incident_id, action, details, created_at) "
            "VALUES (?, 'Analyst note', ?, ?)",
            (incident_id, note, _now()),
        )
        connection.execute(
            "UPDATE incidents SET updated_at = ? WHERE id = ?",
            (_now(), incident_id),
        )


def incident_history(incident_id: int) -> pd.DataFrame:
    with _connect() as connection:
        rows = connection.execute(
            "SELECT action, details, created_at FROM incident_history "
            "WHERE incident_id = ? ORDER BY id DESC",
            (incident_id,),
        ).fetchall()
    return pd.DataFrame([dict(row) for row in rows])
