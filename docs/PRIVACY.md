# Privacy

HirePilot is built for people who want a career tool that respects their data.

This document explains what HirePilot stores, where it runs, and what leaves your machine.

HirePilot is free and open source under the [MIT License](../LICENSE).

---

## Summary

| Question | Answer |
|----------|--------|
| Do I need an account? | **No** |
| Is my data sent to SiliconRoots? | **No** |
| Is there tracking or analytics? | **No** |
| Where does my resume live? | **On your machine** |
| Where does the database live? | **On your machine** |
| What leaves my machine? | **LLM requests (if configured) and public job source fetches** |

---

## Local-first architecture

When you run `docker compose up`, the entire stack executes on hardware you control:

- **PostgreSQL** — profiles, jobs, applications, generated assets
- **Redis** — Celery task coordination
- **File storage** — `./data/uploads` for resume files
- **Ollama** — local LLM inference (default)

There is no SiliconRoots cloud backend. There is no user database in the cloud. There is no telemetry pipeline.

---

## What HirePilot stores locally

| Data | Location |
|------|----------|
| Uploaded resume files | `./data/uploads/` on Docker host |
| Parsed profile | PostgreSQL `personal_profile` table |
| Career knowledge graph | PostgreSQL `career_graph_*` tables |
| Discovered jobs | PostgreSQL `jobs` table |
| Generated assets | PostgreSQL + optional PDF files in `./data/` |
| Career memories | PostgreSQL `career_memories` table |
| Search runs | PostgreSQL `search_runs` table |

You can inspect, export, or delete this data by accessing your local PostgreSQL instance or removing the Docker volumes.

---

## What leaves your machine

### LLM providers

When HirePilot generates tailored resumes, cover letters, or intelligence reports, text is sent to your configured LLM:

| Provider | Default | Data sent |
|----------|---------|-----------|
| **Ollama** | ✅ Yes | Resume excerpts and job descriptions — stays within your Docker network |
| **OpenAI** | Optional | Resume excerpts and job descriptions — sent to OpenAI API if configured |

Configure in `.env`:

```env
LLM_PROVIDER=ollama   # local (recommended)
# LLM_PROVIDER=openai
# OPENAI_API_KEY=sk-...
```

### Job sources

Discovery workers fetch public job listings from configured sources (LinkedIn, Indeed, Greenhouse, etc.). These are standard HTTP/Playwright requests to public URLs. Your resume is **not** uploaded to job boards.

### No other external calls

HirePilot does not phone home. There are no update checks, analytics beacons, or crash reporters embedded in the application.

---

## Network exposure

Default Docker Compose binds ports to your host:

| Port | Service |
|------|---------|
| 3000 | Frontend |
| 8000 | Backend API |
| 5432 | PostgreSQL |
| 6379 | Redis |
| 11434 | Ollama |

**Do not expose these ports to the public internet** without adding authentication and TLS. HirePilot assumes a trusted local or private network.

---

## Application submission

HirePilot **does not submit applications** by default. Even when preparation is complete, submission requires your manual action.

```env
APPLICATION_SUBMISSION_ENABLED=false
```

---

## Your responsibilities

- Keep your Docker host and `.env` file secure
- Choose your LLM provider consciously (local Ollama vs. cloud OpenAI)
- Review generated materials before sending them to employers
- Respect job source terms of service when running discovery

---

## Open source transparency

All data handling code is in this repository. You can audit:

- `backend/app/services/resume_parser.py` — resume extraction
- `backend/app/services/ai_writer.py` — LLM calls
- `backend/app/services/job_sources/` — external job fetches
- `docker-compose.yml` — service topology

---

## Questions

Open a [Question issue](../.github/ISSUE_TEMPLATE/question.md) or read the [FAQ](FAQ.md).

For security concerns, see [SECURITY.md](../SECURITY.md).
