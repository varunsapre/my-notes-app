from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import sqlite3
import time
import bleach

import uvicorn
import os
import uuid
import argparse
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("notes")

app = FastAPI()
DB_NAME = os.getenv("DB_NAME", "notes_canvas.db")

# --- HTML SANITIZATION ---
# Allow only safe HTML tags and attributes for note formatting
ALLOWED_TAGS = ['span', 'br', 'p', 'strong', 'em', 'u']
ALLOWED_ATTRIBUTES = {'span': ['class']}
ALLOWED_CLASSES = ['hl-marker']  # Only allow highlight marker class

def sanitize_html(content: str) -> str:
    """Sanitize HTML content to prevent XSS attacks while preserving safe formatting."""
    if not content:
        return content
    return bleach.clean(
        content,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        strip=True
    )

# --- DETAILED ERROR LOGGING ---
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    error_details = exc.errors()
    print("⚠️  VALIDATION ERROR DETECTED:")
    for error in error_details:
        print(f"   - Field: {'.'.join(str(l) for l in error['loc'])}")
        print(f"     Message: {error['msg']}")
        print(f"     Input: {error.get('input')}")
    return JSONResponse(
        status_code=422,
        content={"detail": error_details, "body": exc.body},
    )

# --- DATABASE SETUP ---
def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        # Note: id is TEXT to accommodate UUIDs
        conn.execute('''
            CREATE TABLE IF NOT EXISTS notes (
                id TEXT PRIMARY KEY, 
                title TEXT, 
                content TEXT,
                x INTEGER, 
                y INTEGER,
                width INTEGER, 
                height INTEGER, 
                theme TEXT,
                updated_at INTEGER
            )
        ''')
init_db()

# --- SCHEMAS ---
class NoteModel(BaseModel):
    title: str
    content: str
    x: int
    y: int
    width: int
    height: int
    theme: str
    updated_at: Optional[int] = None

class NoteResponse(NoteModel):
    id: str # UUID string

# --- ROUTES ---
@app.get("/api/notes", response_model=List[NoteResponse])
def get_notes():
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute("SELECT * FROM notes").fetchall()]

@app.post("/api/notes", response_model=NoteResponse)
def create_note(note: NoteModel):
    logger.info("POST /api/notes | x=%d y=%d w=%d h=%d theme=%s", note.x, note.y, note.width, note.height, note.theme)
    now = int(time.time())
    new_uuid = str(uuid.uuid4()) # Generate UUID

    # Sanitize content before storing
    sanitized_title = bleach.clean(note.title, tags=[], strip=True)
    sanitized_content = sanitize_html(note.content)

    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            "INSERT INTO notes (id, title, content, x, y, width, height, theme, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (new_uuid, sanitized_title, sanitized_content, note.x, note.y, note.width, note.height, note.theme, now)
        )

    # Use model_dump() instead of .dict() for Pydantic V2
    return {**note.model_dump(), "id": new_uuid, "updated_at": now, "title": sanitized_title, "content": sanitized_content}

@app.put("/api/notes/{note_id}")
def update_note(note_id: str, note: NoteModel):
    logger.info("PUT /api/notes/%s | x=%d y=%d w=%d h=%d theme=%s", note_id, note.x, note.y, note.width, note.height, note.theme)
    now = int(time.time())

    # Sanitize content before storing
    sanitized_title = bleach.clean(note.title, tags=[], strip=True)
    sanitized_content = sanitize_html(note.content)

    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.execute(
            "UPDATE notes SET title=?, content=?, x=?, y=?, width=?, height=?, theme=?, updated_at=? WHERE id=?",
            (sanitized_title, sanitized_content, note.x, note.y, note.width, note.height, note.theme, now, note_id)
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Note not found")
        return {"status": "success", "updated_at": now}

@app.delete("/api/notes/{note_id}")
def delete_note(note_id: str):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.execute("DELETE FROM notes WHERE id=?", (note_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Note not found")
        return {"status": "deleted"}

@app.get("/")
def index():
    file_path = os.path.join(os.path.dirname(__file__), "static", "index.html")
    return FileResponse(file_path)

def main():
    """Entry point for the notes app."""
    parser = argparse.ArgumentParser(description="Run the FastAPI notes app.")
    parser.add_argument('--port', type=int, default=8000, help='Port number to run the server on (default: 8000)')
    args = parser.parse_args()
    uvicorn.run(app, host="0.0.0.0", port=args.port)

if __name__ == "__main__":
    main()