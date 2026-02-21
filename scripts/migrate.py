"""Database migration script. Run before starting the app."""

import os
import sqlite3

DB_NAME = os.getenv("DB_NAME", "notes_canvas.db")


def migrate_sqlite(db_name: str):
    with sqlite3.connect(db_name) as conn:
        # Create table if fresh DB (includes user_id from the start)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id TEXT PRIMARY KEY,
                title TEXT,
                content TEXT,
                x INTEGER,
                y INTEGER,
                width INTEGER,
                height INTEGER,
                theme TEXT,
                updated_at INTEGER,
                user_id TEXT NOT NULL DEFAULT 'local-default-user'
            )
        """)

        # Migrate existing DBs missing user_id column
        try:
            conn.execute("ALTER TABLE notes ADD COLUMN user_id TEXT NOT NULL DEFAULT 'local-default-user'")
            print(f"migrate: added user_id column to {db_name}")
        except sqlite3.OperationalError:
            pass  # column already exists

    print(f"migrate: {db_name} schema is up to date")


if __name__ == "__main__":
    migrate_sqlite(DB_NAME)
