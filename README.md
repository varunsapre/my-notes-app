# Notes App

A local-first notes application that runs entirely on your machine. Your notes stay on your computer, under your control.

## Why Local Notes?

- **Complete privacy** - No cloud, no accounts, no tracking
- **Full control** - Your data lives on your machine - backup the db file as per your choice
- **Simple and fast** - Just notes on a canvas
- **Lightweight** - Runs entirely in your browser with local database

## Get Started

```bash
docker-compose up -d 
```

Open `http://localhost:8000` and start taking notes. Your notes are saved to `./data/notes_canvas.db`.

## Alternative: Run Without Docker

```bash
uv sync
uv run notes-app
```

## That's It

- Create notes by clicking on the canvas
- Drag to reposition, resize to adjust
- All notes auto-save to SQLite database
- Stop the container anytime - your notes persist

For configuration and advanced usage, see [docs/](docs/).
