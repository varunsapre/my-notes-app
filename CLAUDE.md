# Claude Instructions

## Project
Local notes app with canvas interface. FastAPI backend + vanilla HTML/JS frontend + SQLite database.

## Critical Rules

### Git Commits
- **NEVER add `Co-Authored-By:` attribution to commit messages**
- Use conventional commits: `type: description`
- Keep subject under 50 characters

### Code
- Use Python's built-in `sqlite3` (NOT pysqlite3)
- Read files before editing
- Only create new files when necessary
- Keep code simple and focused

### Development
- Local dev: `uv run poe serve-dev`
- Docker: `docker-compose up -d`
- Clean build artifacts: `uv run poe clean`
- Database location: `./data/notes_canvas.db` (gitignored)

## Structure
```
app/              # Application code
  main.py         # FastAPI app
  static/         # Frontend
data/             # Database (gitignored)
docs/             # Documentation
```

## References
- [Development Guide](docs/development.md)
- [Docker Guide](docs/docker.md)
- [Project Structure](docs/structure.md)
