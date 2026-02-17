# Docker Guide

## Production-Ready Features

- ✅ Multi-stage build with `uv` for fast dependency installation (~50% faster than pip)
- ✅ Non-root user (`appuser`) for security
- ✅ 4 Uvicorn workers for production performance
- ✅ Health checks enabled
- ✅ Persistent volume mounting for data safety
- ✅ Smaller image size using slim base images

## Quick Start

```bash
# Build and start
docker-compose up -d

# Access the app
open http://localhost:8000

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

## Configuration

### Database Persistence

The `docker-compose.yml` mounts `./data` on your host to `/app/data` in the container:

```yaml
volumes:
  - ./data:/app/data
```

**To use a different location**, edit `docker-compose.yml`:
```yaml
volumes:
  - /path/to/my/notes:/app/data  # Change to any directory
```

### Port Configuration

Change the host port in `docker-compose.yml`:
```yaml
ports:
  - "3000:8000"  # Host:Container
```

### Environment Variables

Add environment variables in `docker-compose.yml`:
```yaml
environment:
  - DB_NAME=/app/data/custom_notes.db
  - LOG_LEVEL=debug
```

## Dockerfile Structure

### Stage 1: Builder
- Uses `ghcr.io/astral-sh/uv:python3.12-bookworm-slim`
- Installs dependencies with `uv sync`
- Builds the application package

### Stage 2: Runtime
- Uses `python:3.12-slim-bookworm`
- Creates non-root user
- Copies virtual environment from builder
- Sets up data directory with proper permissions
- Runs with `uvicorn` in production mode

## Building

### Standard Build
```bash
docker-compose build
```

### Rebuild from Scratch
```bash
docker-compose build --no-cache
```

### Build with Specific Tag
```bash
docker build -t my-notes-app:v1.0.0 .
```

## Running

### With docker-compose (Recommended)
```bash
docker-compose up -d
```

### Without docker-compose
```bash
# Build
docker build -t my-notes-app .

# Run
docker run -d \
  -p 8000:8000 \
  -v $(pwd)/data:/app/data \
  -e DB_NAME=/app/data/notes_canvas.db \
  --name notes-app \
  my-notes-app
```

## Health Checks

The container includes a health check that runs every 30 seconds:
```bash
# Check health status
docker-compose ps

# View health check logs
docker inspect my-notes-app_notes-app_1 | jq '.[0].State.Health'
```

## Logs

```bash
# Follow logs
docker-compose logs -f

# Last 100 lines
docker-compose logs --tail 100

# Specific service logs
docker-compose logs notes-app
```

## Troubleshooting

### Container won't start
```bash
# Check logs
docker-compose logs

# Check if port is already in use
lsof -i :8000

# Restart
docker-compose restart
```

### Database not persisting
- Verify `./data` directory exists
- Check volume mount in `docker-compose.yml`
- Ensure `DB_NAME` environment variable points to `/app/data/`

### Permission errors
The container runs as `appuser` (non-root). If you see permission errors:
```bash
# Fix data directory permissions
chmod -R 755 ./data
```

## Production Deployment

### Using Docker Compose
1. Set proper environment variables in `docker-compose.yml`
2. Configure reverse proxy (nginx, caddy) for HTTPS
3. Set `restart: unless-stopped` in `docker-compose.yml`
4. Use docker-compose to manage the service

### Using Docker Swarm/Kubernetes
- Container is ready for orchestration
- Expose port 8000
- Mount persistent volume for `/app/data`
- Set `DB_NAME` environment variable
- Configure health checks (already included)

## Image Size

The multi-stage build keeps the final image small:
- Builder stage: ~500MB (not shipped)
- Runtime image: ~150MB (shipped)

## Security Notes

- Runs as non-root user (`appuser`)
- No unnecessary packages in runtime image
- Health checks for monitoring
- Environment-based configuration (12-factor app)
