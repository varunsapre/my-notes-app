import argparse
import json
import logging
import os
import time as _time
from uuid import UUID

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

from app.db import create_db
from app.sanitize import sanitize_content, sanitize_title, validate_theme

# --- LOGGING ---
LOG_FORMAT = os.getenv("LOG_FORMAT", "text")


class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps(
            {
                "ts": self.formatTime(record),
                "level": record.levelname,
                "logger": record.name,
                "msg": record.getMessage(),
            }
        )


def setup_logging():
    level = logging.INFO
    if LOG_FORMAT == "json":
        handler = logging.StreamHandler()
        handler.setFormatter(JsonFormatter())
        logging.root.handlers = [handler]
    else:
        logging.basicConfig(level=level, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    logging.root.setLevel(level)


setup_logging()
logger = logging.getLogger("notes")

# --- APP ---
app = FastAPI()
DEFAULT_USER_ID = "local-default-user"
db = create_db(os.getenv("DB_NAME", "notes_canvas.db"))


# --- MIDDLEWARE ---
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = _time.perf_counter()
    response = await call_next(request)
    duration_ms = (_time.perf_counter() - start) * 1000
    logger.info("%s %s %d %.1fms", request.method, request.url.path, response.status_code, duration_ms)
    return response


# --- DETAILED ERROR LOGGING ---
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    error_details = exc.errors()
    logger.warning("Validation error: %s", error_details)
    return JSONResponse(
        status_code=422,
        content={"detail": error_details, "body": exc.body},
    )


# --- SCHEMAS ---
class NoteModel(BaseModel):
    title: str = Field(max_length=500)
    content: str = Field(max_length=100_000)
    x: int
    y: int
    width: int = Field(ge=200, le=3000)
    height: int = Field(ge=200, le=3000)
    theme: str = Field(max_length=50)
    updated_at: int | None = None


class NoteResponse(NoteModel):
    id: str  # UUID string


# --- ROUTES ---
@app.get("/api/notes", response_model=list[NoteResponse])
def get_notes():
    return db.get_notes(DEFAULT_USER_ID)


@app.post("/api/notes", response_model=NoteResponse)
def create_note(note: NoteModel):
    clean = note.model_dump()
    clean["title"] = sanitize_title(clean["title"])
    clean["content"] = sanitize_content(clean["content"])
    clean["theme"] = validate_theme(clean["theme"])
    return db.create_note(DEFAULT_USER_ID, clean)


@app.put("/api/notes/{note_id}")
def update_note(note_id: UUID, note: NoteModel):
    clean = note.model_dump()
    clean["title"] = sanitize_title(clean["title"])
    clean["content"] = sanitize_content(clean["content"])
    clean["theme"] = validate_theme(clean["theme"])
    result = db.update_note(str(note_id), DEFAULT_USER_ID, clean)
    if result is None:
        raise HTTPException(status_code=404, detail="Note not found")
    return result


@app.delete("/api/notes/{note_id}")
def delete_note(note_id: UUID):
    if not db.delete_note(str(note_id), DEFAULT_USER_ID):
        raise HTTPException(status_code=404, detail="Note not found")
    return {"status": "deleted"}


@app.get("/")
def index():
    file_path = os.path.join(os.path.dirname(__file__), "static", "index.html")
    return FileResponse(file_path)


def main():
    """Entry point for the notes app."""
    parser = argparse.ArgumentParser(description="Run the FastAPI notes app.")
    parser.add_argument("--port", type=int, default=8000, help="Port number to run the server on (default: 8000)")
    args = parser.parse_args()
    uvicorn.run(app, host="0.0.0.0", port=args.port)


if __name__ == "__main__":
    main()
