# HirePilot Architecture

HirePilot is a local-first AI Career Operating System maintained by [SiliconRoots](https://github.com/siliconroots). It runs entirely on your machine via Docker Compose.

Released under the [MIT License](../LICENSE).

---

## System overview

<p align="center">
  <img src="images/architecture.png" alt="HirePilot architecture" width="90%" />
</p>

```mermaid
flowchart TB
    subgraph client["Your Machine"]
        user["User"]
        frontend["Next.js Frontend :3000"]
    end

    subgraph api["API Layer"]
        backend["FastAPI Backend :8000"]
    end

    subgraph workers["Background Workers"]
        celery["Celery Worker"]
        beat["Celery Beat"]
    end

    subgraph data["Local Data"]
        postgres[("PostgreSQL")]
        redis[("Redis")]
        uploads["./data/uploads"]
    end

    subgraph external["External (optional)"]
        ollama["Ollama :11434"]
        openai["OpenAI API"]
        sources["Job Sources"]
    end

    user --> frontend
    frontend --> backend
    backend --> postgres
    backend --> redis
    backend --> ollama
    backend -.-> openai
    redis --> celery
    beat --> celery
    celery --> postgres
    celery --> sources
    celery --> ollama
    backend --> uploads
```

---

## Services

| Service | Technology | Responsibility |
|---------|------------|----------------|
| **Frontend** | Next.js 16, React 19, Tailwind | Dashboard, onboarding, filters, job review |
| **Backend** | FastAPI, SQLAlchemy, Pydantic | REST API, resume parsing, scoring, intelligence |
| **Worker** | Celery | Background job discovery, asset preparation, agents |
| **Beat** | Celery Beat | Scheduled morning career OS automation |
| **PostgreSQL** | Postgres 16 | Profiles, jobs, applications, assets, graph |
| **Redis** | Redis 7 | Celery broker and result backend |
| **Ollama** | Ollama | Default local LLM — no cloud API required |
| **Playwright** | Chromium (in backend image) | Browser automation for Indeed, Naukri |

Configuration: [`docker-compose.yml`](../docker-compose.yml)

---

## Request flow

### Onboarding

1. User uploads resume via frontend
2. Backend stores file in `./data/uploads`
3. `ResumeParser` extracts profile (PDF, DOCX, TXT, MD)
4. `Career Knowledge Graph` nodes/edges persisted to PostgreSQL
5. User confirms profile, location prefs, search keywords
6. Celery task `discover_jobs` queued

### Job discovery

1. `JobSearchService` loads profile defaults (keywords, locations)
2. Source adapters fetch listings in parallel (with per-source error isolation)
3. `MatchScorer` scores each job against profile
4. Jobs upserted to PostgreSQL with source priority and dedup keys
5. Shortlisted jobs flagged for preparation

### Application preparation

1. `ApplicationPreparer` generates resume, cover letter, outreach
2. `ResumeIntelligenceService` produces evidence report
3. `CompanyIntelligenceService` researches company context
4. `InterviewPreparationService` generates question packs
5. Assets stored in PostgreSQL — submission blocked by safety gate

---

## Core modules

| Module | Path | Role |
|--------|------|------|
| Resume Parser | `services/resume_parser.py` | Extract profile from uploaded files |
| Personal OS | `services/personal_os.py` | Profile, briefing, memories, command center |
| Job Search | `services/job_search.py` | Orchestrate sources, score, store jobs |
| Scoring | `services/scoring.py` | Multi-dimensional match scoring |
| Location Filters | `services/location_filters.py` | Country/city/remote filtering |
| Application Preparer | `services/application/preparer.py` | Generate application assets |
| Safety Gate | `services/application/safety.py` | Block auto-submission |
| Intelligence | `services/intelligence.py` | Company, resume, interview, salary analysis |
| Agents | `services/agents.py` | Background agent orchestration |
| Job Sources | `services/job_sources/` | Isolated adapters per source |

---

## Job source adapters

Each adapter implements `JobSource` from `job_sources/base.py`:

| Adapter | File | Method |
|---------|------|--------|
| Greenhouse | `ats.py` | HTTP API |
| Lever | `ats.py` | HTTP API |
| Ashby | `ats.py` | HTTP API |
| SmartRecruiters | `ats.py` | HTTP API |
| Career pages | `ats.py` | HTTP + HTML parsing |
| LinkedIn | `aggregators.py` | Guest API |
| Indeed | `aggregators.py` | Playwright |
| Naukri | `aggregators.py` | Playwright |
| Remote feeds | `public_feeds.py` | HTTP JSON/RSS |

Registry: `job_sources/registry.py` — human-readable labels for UI.

---

## Data model

| Table | Purpose |
|-------|---------|
| `resume_documents` | Uploaded file metadata and parsed text |
| `personal_profile` | Active career profile (confirmed by user) |
| `career_graph_nodes` / `career_graph_edges` | Knowledge graph |
| `jobs` | Discovered jobs with scores and source metadata |
| `applications` | Local application tracker |
| `generated_assets` | Resumes, letters, outreach, prep material |
| `company_intelligence_reports` | Company research per job |
| `career_memories` | Persistent career context |
| `search_runs` | Discovery run history |

Schema: `backend/app/models/entities.py`

---

## LLM integration

| Provider | Config | Default |
|----------|--------|---------|
| Ollama | `LLM_PROVIDER=ollama` | ✅ |
| OpenAI | `LLM_PROVIDER=openai` | Optional |

Writer: `services/ai_writer.py` — generates tailored content with deterministic fallbacks when LLM is unavailable.

---

## Safety boundary

```env
APPLICATION_SUBMISSION_ENABLED=false
```

HirePilot prepares application packages but never submits them unless this flag is explicitly enabled. The product assumes manual review is the default workflow.

---

## Related docs

- [Installation](INSTALLATION.md)
- [Privacy](PRIVACY.md)
- [FAQ](FAQ.md)
- [Roadmap](ROADMAP.md)
- [Contributing](../CONTRIBUTING.md)
