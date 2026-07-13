# Installation

Install and run HirePilot on your machine in minutes.

HirePilot is free and open source under the [MIT License](../LICENSE).

---

## Prerequisites

| Requirement | Version | Notes |
|-------------|---------|-------|
| [Docker](https://docs.docker.com/get-docker/) | 24+ | Required |
| [Docker Compose](https://docs.docker.com/compose/install/) | v2+ | Included with Docker Desktop |
| [Git](https://git-scm.com/) | Any recent | To clone the repository |
| RAM | 8 GB+ recommended | Ollama model + Playwright |
| Disk | 10 GB+ free | Docker images + Ollama model |

Optional:

- **OpenAI API key** — if you prefer cloud LLM over local Ollama
- **Python 3.12+ / Node.js 22+** — for development outside Docker

---

## Quick install (Docker Compose)

```bash
git clone https://github.com/siliconroots/hirepilot.git
cd hirepilot
cp .env.example .env
docker compose up --build
```

Open **http://localhost:3000** and upload your resume.

| Service | URL |
|---------|-----|
| App | http://localhost:3000 |
| API | http://localhost:8000 |
| API docs (Swagger) | http://localhost:8000/docs |
| Ollama | http://localhost:11434 |

---

## First boot

The first run takes longer because:

1. Docker builds backend and frontend images
2. Ollama pulls the configured model (`llama3.1:8b` by default)
3. Playwright Chromium is installed in the backend image

Allow **5–15 minutes** on first boot. Subsequent starts are fast.

Check progress:

```bash
docker compose logs -f ollama-init backend
```

---

## Environment configuration

Copy the template:

```bash
cp .env.example .env
```

### Default (local Ollama — recommended)

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.1:8b
OLLAMA_BASE_URL=http://ollama:11434
APPLICATION_SUBMISSION_ENABLED=false
```

### Optional OpenAI

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here
```

When using OpenAI, resume excerpts and job descriptions are sent to the OpenAI API. See [Privacy](PRIVACY.md).

### Smaller Ollama model (low memory)

```env
OLLAMA_MODEL=llama3.2:3b
```

---

## Supported resume formats

| Format | Extension |
|--------|-----------|
| PDF | `.pdf` |
| Word | `.docx` |
| Plain text | `.txt` |
| Markdown | `.md`, `.markdown` |

Uploaded files are stored at `./data/uploads` on your Docker host.

---

## Verify installation

```bash
# All services running
docker compose ps

# Backend health
curl http://localhost:8000/health

# Profile endpoint (after onboarding)
curl http://localhost:8000/api/v1/profile
```

---

## Stop and restart

```bash
# Stop
docker compose down

# Stop and remove volumes (deletes all local data)
docker compose down -v

# Restart
docker compose up -d
```

---

## Local development (without Docker)

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium

# Requires PostgreSQL and Redis running locally
export DATABASE_URL=postgresql+psycopg://hirepilot:hirepilot@localhost:5432/hirepilot
export REDIS_URL=redis://localhost:6379/0

python -m pytest
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
export INTERNAL_API_URL=http://localhost:8000/api/v1
export NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
npm run dev
```

Open http://localhost:3000

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Port 3000 in use | Change frontend port in `docker-compose.yml` |
| Ollama OOM | Use smaller model: `OLLAMA_MODEL=llama3.2:3b` |
| Frontend blank / slow | Wait for backend health check; check `docker compose logs backend` |
| Zero jobs from Indeed/Naukri | Anti-bot — try again or check worker logs |
| Permission denied on `./data` | `mkdir -p data/uploads && chmod 755 data` |

More: [FAQ](FAQ.md)

---

## Production notes

HirePilot has **no built-in authentication**. For VPS deployment:

- Bind ports to localhost or place behind a reverse proxy with auth
- Change default PostgreSQL credentials
- Keep `APPLICATION_SUBMISSION_ENABLED=false`
- See [SECURITY.md](../SECURITY.md)

---

## Next steps

1. Upload your resume at http://localhost:3000
2. Review parsed profile, location, and search keywords
3. Run job discovery
4. Explore the [Architecture](ARCHITECTURE.md) and [Roadmap](ROADMAP.md)

---

## Related docs

- [Architecture](ARCHITECTURE.md)
- [Privacy](PRIVACY.md)
- [FAQ](FAQ.md)
- [Contributing](../CONTRIBUTING.md)
