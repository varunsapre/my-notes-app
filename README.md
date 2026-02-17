# Simple Notes App

Local, safe, easy-to-use notes app with canvas interface!

## Features
- 📝 Create, edit, and delete notes
- 🎨 Customizable themes
- 📍 Drag-and-drop canvas interface
- 💾 SQLite database for local storage
- 🐳 Production-ready Docker setup

## Quick Start

### Option 1: Docker (Recommended)
```bash
# Start the app
docker-compose up -d

# Access at http://localhost:8000
```

Your notes will be saved in `./data/notes_canvas.db`. You can:
- Change the database location by editing `docker-compose.yml`
- Backup your notes by copying the `data/` folder
- Use different databases by pointing to different directories

### Option 2: Local Development
```bash
# Install dependencies with uv
uv sync

# Run the app
uv run notes-app

# Or with custom port
uv run notes-app --port 3000

# Or directly with Python
uv run python -m app.main
```

## Database Location
- **Docker**: Set via `DB_NAME` environment variable (default: `/app/data/notes_canvas.db`)
- **Local**: Defaults to `notes_canvas.db` in the current directory

## Project Structure
```
my-notes-app/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI application
│   └── static/
│       └── index.html    # Frontend UI
├── data/                  # Database storage (gitignored)
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── uv.lock
└── README.md
```

## Production Features
- ✅ Multi-stage Docker build with `uv` for fast builds
- ✅ Non-root user for security
- ✅ Health checks enabled
- ✅ 4 Uvicorn workers for better performance
- ✅ Persistent volume mounting for data safety

