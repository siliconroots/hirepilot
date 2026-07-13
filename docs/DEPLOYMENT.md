# Deployment

Deploy HirePilot on infrastructure you control.

**Default assumption:** single local user, no public exposure. HirePilot has **no built-in authentication**.

MIT License — see [LICENSE](../LICENSE). Security: [SECURITY.md](../SECURITY.md).

---

## Deployment models

| Model | Best for | Notes |
|-------|----------|-------|
| **Docker Compose (default)** | Local machine, homelab | `docker compose up --build` |
| **Single VPS** | Personal remote instance | Firewall + reverse proxy required |
| **Split services** | Production self-host | Separate DB, Redis, workers |

---

## Docker Compose (recommended)

```bash
git clone https://github.com/siliconroots/hirepilot.git
cd hirepilot
cp .env.example .env
docker compose up -d --build
```

Services: frontend `:3000`, backend `:8000`, postgres `:5432`, redis `:6379`, ollama `:11434`.

Full setup: [INSTALLATION.md](INSTALLATION.md)

---

## Production topology

```
                    ┌─────────────────┐
                    │  Reverse proxy  │  TLS, auth (you provide)
                    │  nginx / Caddy  │
                    └────────┬────────┘
                             │
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
        ┌──────────┐  ┌──────────┐  ┌──────────────┐
        │ Frontend │  │ Backend  │  │ Celery       │
        │ Next.js  │  │ FastAPI  │  │ Worker+Beat  │
        └──────────┘  └────┬─────┘  └──────┬───────┘
                           │               │
                    ┌──────┴──────┐   ┌──────┴──────┐
                    │ PostgreSQL  │   │    Redis    │
                    └─────────────┘   └─────────────┘
                           │
                    ┌──────┴──────┐
                    │   Ollama    │  or OpenAI API
                    └─────────────┘
```

Persistent data:

- PostgreSQL volume — profiles, jobs, applications
- `./data/uploads` — resume files
- `./data/` — generated PDFs (if enabled)

---

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `DATABASE_URL` | Yes | PostgreSQL connection string |
| `REDIS_URL` | Yes | Redis for Celery |
| `CELERY_BROKER_URL` | Yes | Celery broker |
| `CELERY_RESULT_BACKEND` | Yes | Celery results |
| `LLM_PROVIDER` | Yes | `ollama` (default) or `openai` |
| `OLLAMA_BASE_URL` | If Ollama | Default `http://ollama:11434` in Compose |
| `OLLAMA_MODEL` | If Ollama | Default `llama3.1:8b` |
| `OPENAI_API_KEY` | If OpenAI | Cloud LLM key |
| `APPLICATION_SUBMISSION_ENABLED` | No | Keep `false` unless you understand the risk |
| `NEXT_PUBLIC_API_URL` | Frontend | Public API URL the browser calls |

Template: `.env.example`

---

## Security checklist

- [ ] Do **not** expose ports 3000, 8000, 5432, 6379, 11434 to the public internet without auth
- [ ] Change default PostgreSQL credentials from `.env.example`
- [ ] Store `OPENAI_API_KEY` in a secrets manager, not in git
- [ ] Keep `APPLICATION_SUBMISSION_ENABLED=false` for manual-review workflow
- [ ] Enable TLS at the reverse proxy
- [ ] Patch Docker host and pull image updates regularly

Full policy: [SECURITY.md](../SECURITY.md) · Privacy: [PRIVACY.md](PRIVACY.md)

---

## Scaling notes

- **Backend:** stateless — scale horizontally behind a load balancer
- **Workers:** run dedicated Celery replicas for discovery vs. intelligence queues
- **Ollama:** GPU node recommended for faster inference; or switch to OpenAI
- **Job sources:** add per-source rate limits in adapter code; respect ToS
- **Storage:** mount `./data` on persistent volume or migrate to S3-compatible storage

---

## VPS quick deploy

1. Provision Ubuntu 24.04+ with Docker installed
2. Clone repo and configure `.env`
3. Bind services to `127.0.0.1` only in `docker-compose.yml` overrides
4. Put Caddy/nginx in front with basic auth or OAuth2 proxy
5. Restrict firewall: allow 443 only

---

## Related

- [Installation](INSTALLATION.md)
- [Architecture](ARCHITECTURE.md)
- [Testing](TESTING.md)
- [FAQ](FAQ.md)
