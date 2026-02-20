# Development Guide

## Running the App

### Local Development
```bash
# Install dependencies
uv sync

# Run with hot-reload (recommended for development)
uv run poe serve-dev

# Run in production mode
uv run poe serve
# or
uv run notes-app

# Custom port
uv run notes-app --port 3000
```

### Docker
```bash
# Build and start
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down

# Rebuild after changes
docker-compose build
```

## Task Commands (via poethepoet)

```bash
# List all tasks
uv run poe

# Clean build artifacts (safe - keeps .venv, .vscode, data/)
uv run poe clean

# Nuclear clean (removes everything not in git)
uv run poe clean-all

# Run production server
uv run poe serve

# Run dev server with hot-reload
uv run poe serve-dev
```

## Database

### Location
- **Local**: `notes_canvas.db` in project root (default)
- **Docker**: `/app/data/notes_canvas.db` (mounted to `./data/` on host)

### Environment Variable
Set `DB_NAME` to use a custom database location:
```bash
DB_NAME=/path/to/custom.db uv run notes-app
```

### Persistence
The `./data/` directory is gitignored but persists between Docker restarts. Users can:
- Backup notes by copying the `data/` folder
- Use different databases by changing the volume mount in `docker-compose.yml`

## Testing Workflow

Before committing significant changes:
1. Test locally: `uv run poe serve-dev`
2. Test Docker build: `docker-compose build`
3. Test Docker runtime: `docker-compose up -d`
4. Verify database: Check `./data/notes_canvas.db` exists
5. Test API: `curl http://localhost:8000/api/notes`

## Dependencies

### Production
- `fastapi` - Web framework
- `pydantic` - Data validation
- `uvicorn` - ASGI server

### Development
- `poethepoet` - Task runner

### Important Notes
- **Do NOT add `pysqlite3`** - We use Python's built-in `sqlite3` module
- Python 3.12+ required
- No external database needed (SQLite is built-in)

## Code Style

### Python
- Follow PEP 8 guidelines
- Use FastAPI best practices
- Keep route handlers simple and focused
- Use Pydantic models for validation

### File Operations
- Always `Read` before `Edit`
- Prefer `Edit` over `Write` for existing files
- Only create new files when absolutely necessary
- Don't add comments/docstrings unless requested

## Git Workflow

### Commit Messages
Format: `type: description`

Types:
- `feat` - New feature
- `fix` - Bug fix
- `chore` - Maintenance (deps, config)
- `docs` - Documentation
- `refactor` - Code refactoring
- `test` - Tests

Example:
```
feat: add note export functionality
```

### Never Commit
- Database files (`*.db`)
- Virtual environments (`.venv/`)
- Build artifacts (`*.egg-info/`, `__pycache__/`, `dist/`)
- IDE settings (unless explicitly requested)

## Next Steps

### User accounts & authentication
- Auth System is optional for local deployments, needs to be controlled by something secure (should not be possible to deploy this way in production)
- When disabled (local/single-user): no login required, all notes belong to a fixed default user internally
- When enabled (hosted/shared): enforces auth middleware, login/signup UI
- Add auth system (session-based or JWT)
- New `users` table (id, email/username, password hash)
- Add `user_id` foreign key to `notes` table
- API middleware to enforce auth on all `/api/notes` endpoints when enabled
- Migrate existing notes (assign to default user)

### Database encryption
- Encrypt note content at rest (title + content fields)
- Evaluate approach: application-level encryption (e.g. `cryptography` / Fernet) vs SQLCipher
- Key management strategy (per-user keys vs server key)
- Consider: search/filtering becomes harder with encrypted content
