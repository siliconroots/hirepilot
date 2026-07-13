# Docker Deployment & Configuration Guide

HirePilot is designed to run entirely locally using Docker and Docker Compose. This document provides technical insights into the containers stack, environment configurations, and network architecture.

---

## Service Containers Stack

Our `docker-compose.yml` configures 7 dedicated services:

1. **`db`**: PostgreSQL 16 database. Persists user profiles, career graph data, discovered jobs, and application status.
2. **`redis`**: Redis 7 cache. Acts as the Celery task broker and results storage backend.
3. **`backend`**: FastAPI application running on Uvicorn. Serves REST API endpoints on port `8000`.
4. **`celery_worker`**: Background worker process that scrapes job boards and generates tailored assets.
5. **`celery_beat`**: Scheduler that triggers morning briefings and routine scrapers.
6. **`ollama`**: Local inference engine for running open-source LLMs (defaulting to Llama 3.1 8B).
7. **`frontend`**: Next.js single-page application. Serves the browser dashboard on port `3000`.

---

## Port Mappings & Exposure

| Service | Internal Port | Host Port | Purpose |
|---------|---------------|-----------|---------|
| `frontend` | `3000` | `3000` | User Web Interface |
| `backend` | `8000` | `8000` | API & OpenAPI Docs |
| `db` | `5432` | `5432` | Postgres database access (change passwords in `.env`) |
| `redis` | `6379` | `6379` | Celery broker communication |
| `ollama` | `11434` | `11434` | Local model serving |

---

## Persistent Storage Volumes

Data is stored persistently in named Docker volumes to ensure context is retained across container rebuilds:

- **`postgres_data`**: Bound to `/var/lib/postgresql/data` inside the `db` container.
- **`ollama_data`**: Bound to `/root/.ollama` inside the `ollama` container to avoid re-downloading model weights (e.g. Llama 3.1 8B) on restart.
- **`app_data`**: Shared directory at `./data` on the host to hold resume uploads and tailored PDF/Markdown assets.

---

## Core Environment Variables (`.env`)

A default `.env` is created from `.env.example`. Key settings:

```env
# Infrastructure Config
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_secure_password
POSTGRES_DB=hirepilot
REDIS_URL=redis://redis:6379/0

# LLM Providers (ollama or openai)
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://ollama:11434
OLLAMA_MODEL=llama3.1:8b

# Optional OpenAI config
# LLM_PROVIDER=openai
# OPENAI_API_KEY=sk-proj-xxxxxxxx

# Security Gate
APPLICATION_SUBMISSION_ENABLED=false
```

---

## Network Architecture

All containers run inside a custom bridge network defined in `docker-compose.yml`. 
- Frontend calls Backend via the host's loopback (`http://localhost:8000`) or Docker network aliases if Server-Side Rendered.
- Workers and Beat connect directly to Redis and PostgreSQL using internal service names (`redis`, `db`).
