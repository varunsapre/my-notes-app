from __future__ import annotations

import sqlite3
import time
import uuid
from typing import Protocol


class NoteRepository(Protocol):
    """Interface for note storage backends."""

    def get_notes(self, user_id: str) -> list[dict]: ...
    def create_note(self, user_id: str, note: dict) -> dict: ...
    def update_note(self, note_id: str, user_id: str, note: dict) -> dict | None: ...
    def delete_note(self, note_id: str, user_id: str) -> bool: ...


class SQLiteNoteDB:
    """SQLite implementation of NoteRepository.

    Extracted from app/main.py. All queries are scoped by user_id
    for per-user isolation.
    """

    def __init__(self, db_name: str):
        self.db_name = db_name

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        return conn

    def get_notes(self, user_id: str) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM notes WHERE user_id = ?", (user_id,)).fetchall()
            return [dict(row) for row in rows]

    def create_note(self, user_id: str, note: dict) -> dict:
        now = int(time.time())
        new_id = str(uuid.uuid4())
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO notes (id, title, content, x, y, width, height, theme, updated_at, user_id) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    new_id,
                    note["title"],
                    note["content"],
                    note["x"],
                    note["y"],
                    note["width"],
                    note["height"],
                    note["theme"],
                    now,
                    user_id,
                ),
            )
        return {**note, "id": new_id, "updated_at": now}

    def update_note(self, note_id: str, user_id: str, note: dict) -> dict | None:
        now = int(time.time())
        with self._connect() as conn:
            cursor = conn.execute(
                "UPDATE notes SET title=?, content=?, x=?, y=?, width=?, height=?, theme=?, updated_at=? "
                "WHERE id=? AND user_id=?",
                (
                    note["title"],
                    note["content"],
                    note["x"],
                    note["y"],
                    note["width"],
                    note["height"],
                    note["theme"],
                    now,
                    note_id,
                    user_id,
                ),
            )
            if cursor.rowcount == 0:
                return None
            return {"status": "success", "updated_at": now}

    def delete_note(self, note_id: str, user_id: str) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM notes WHERE id=? AND user_id=?", (note_id, user_id))
            return cursor.rowcount > 0


def create_db(db_name: str) -> NoteRepository:
    """Factory function. Returns the appropriate DB backend."""
    return SQLiteNoteDB(db_name)
