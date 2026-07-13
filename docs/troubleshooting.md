# Troubleshooting Guide

This guide covers common issues encountered during local development or Docker deployment of HirePilot, along with resolutions.

---

## 1. Ollama Connection Issues

### Symptom:
FastAPI logs show connection timeouts or host unreachable errors (`ConnectionRefusedError: [Errno 111] Connect call failed`).

### Fixes:
1. **Ensure Ollama Container is Running**:
   ```bash
   docker compose ps ollama
   ```
2. **Verify Port Mapping**:
   If running the backend locally outside Docker, make sure your `.env` specifies:
   ```env
   OLLAMA_BASE_URL=http://localhost:11434
   ```
   If running inside Docker Compose, it should use the container bridge network alias:
   ```env
   OLLAMA_BASE_URL=http://ollama:11434
   ```
3. **Pre-pull the Model**:
   If your model is not loaded, backend calls may timeout. Manually trigger model pulling:
   ```bash
   docker compose exec ollama ollama pull llama3.1:8b
   ```

---

## 2. PostgreSQL Migration & Connection Locks

### Symptom:
Backend initialization hangs or raises migration locks errors during startup.

### Fixes:
1. **Restart DB Container**:
   If migrations got interrupted, database state may remain locked.
   ```bash
   docker compose restart db
   ```
2. **Clear Postgres Lock State**:
   If using Alembic migrations manually and it hangs:
   ```sql
   SELECT pg_advisory_unlock_all();
   ```
3. **Database Credentials Mismatch**:
   Ensure `DATABASE_URL` in `backend/app/core/config.py` (or environment) matches database setup credentials in `docker-compose.yml`.

---

## 3. Celery Worker Hangs & Tasks Pending

### Symptom:
Tasks triggered from the dashboard (e.g. Job Discovery or Application Preparation) remain stuck in `PENDING` state indefinitely.

### Fixes:
1. **Verify Celery Process**:
   Ensure the worker container is running:
   ```bash
   docker compose ps celery_worker
   ```
2. **Flush Redis Queue**:
   If the redis broker is overloaded with dead tasks:
   ```bash
   docker compose exec redis redis-cli flushall
   ```
3. **Check Worker Logs**:
   Inspect workers console output for Python exceptions:
   ```bash
   docker compose logs -f celery_worker
   ```
