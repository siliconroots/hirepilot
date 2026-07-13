<p align="center">
  <img src="assets/images/hero.png" alt="HirePilot — Your Personal AI Career Operating System" width="100%" />
</p>

<h1 align="center">HirePilot</h1>

<p align="center">
  <strong>Your Personal AI Career Operating System</strong>
</p>

<p align="center">
  Part of the <strong><a href="https://siliconroots.github.io">SiliconRoots</a></strong> Open Source Ecosystem · Open source under <a href="LICENSE">MIT License</a>
</p>

<p align="center">
  <a href="https://github.com/siliconroots/stackpilot"><strong>StackPilot</strong></a> ·
  <a href="https://github.com/siliconroots/hirepilot"><strong>HirePilot</strong></a> ·
  <a href="https://siliconroots.github.io"><strong>SiliconRoots Website</strong></a>
</p>

<p align="center">
  Upload your resume once. HirePilot discovers roles across 13+ job sources, scores fit against your profile,<br />
  and prepares evidence-backed application packs — on hardware you control.
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="MIT License" /></a>
  <a href="https://www.docker.com/"><img src="https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white" alt="Docker" /></a>
  <a href="https://fastapi.tiangolo.com/"><img src="https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white" alt="FastAPI" /></a>
  <a href="https://nextjs.org/"><img src="https://img.shields.io/badge/Next.js-000000?logo=next.js&logoColor=white" alt="Next.js" /></a>
  <a href="https://www.postgresql.org/"><img src="https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL" /></a>
  <a href="https://redis.io/"><img src="https://img.shields.io/badge/Redis-DC382D?logo=redis&logoColor=white" alt="Redis" /></a>
  <a href="https://docs.celeryq.dev/"><img src="https://img.shields.io/badge/Celery-37814A?logo=celery&logoColor=white" alt="Celery" /></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white" alt="Python" /></a>
  <img src="https://img.shields.io/badge/Open%20Source-Yes-success" alt="Open Source" />
  <img src="https://img.shields.io/badge/Local%20First-Yes-8B5CF6" alt="Local First" />
  <img src="https://img.shields.io/github/stars/siliconroots/hirepilot?style=social" alt="GitHub Stars" />
  <img src="https://img.shields.io/github/issues/siliconroots/hirepilot" alt="GitHub Issues" />
  <img src="https://img.shields.io/github/issues-pr/siliconroots/hirepilot" alt="GitHub PRs" />
</p>

<p align="center">
  <a href="#quick-start"><strong>Quick Start</strong></a> ·
  <a href="#features"><strong>Features</strong></a> ·
  <a href="#architecture"><strong>Architecture</strong></a> ·
  <a href="docs/INSTALLATION.md"><strong>Installation</strong></a> ·
  <a href="docs/FAQ.md"><strong>FAQ</strong></a> ·
  <a href="CONTRIBUTING.md"><strong>Contributing</strong></a>
</p>

---

**HirePilot** is a flagship open-source project from [SiliconRoots](https://github.com/siliconroots). It is not another job board, resume SaaS, or cloud career coach. It is a **local-first career operating system** — the kind of tool you run on your own machine, inspect in your own repo, and trust with the most sensitive document you have: your resume.

No signup. No subscription. No vendor lock-in. **MIT License** — free to use, fork, and ship.

> Job boards show listings. HirePilot runs a career loop: parse → discover → score → tailor → prepare → decide.

---

## Why HirePilot exists

Most job search tools optimize for engagement. HirePilot optimizes for **evidence and control**.

| Typical tool | HirePilot |
|--------------|-----------|
| Resume stored in someone else's cloud | Resume stays in `./data/uploads` on your machine |
| Generic AI rewrites with invented bullets | Tailoring grounded in your uploaded resume via the Evidence Engine |
| Auto-apply features you did not ask for | Application submission **disabled by default** — you review everything |
| One job board, one feed | 13+ sources — ATS APIs, aggregators, remote boards |
| Account required before value | Upload resume → start in minutes |

---

## Demo

<p align="center">
  <img src="assets/images/demo.gif" alt="HirePilot walkthrough: upload, profile, discovery, prepare" width="90%" />
</p>

*Placeholder animation showing the core loop. Record a real walkthrough and replace `assets/images/demo.gif` before the public launch. See [docs/IMAGE_ASSETS.md](docs/IMAGE_ASSETS.md).*

---

## Screenshots

Each image below maps to a real product surface. Current files are **branded placeholders** — swap them with captures from `localhost:3000` when you are ready to announce.

### Dashboard — Morning Briefing

<p align="center">
  <img src="assets/images/dashboard.png" alt="HirePilot dashboard with morning briefing" width="90%" />
</p>

Your daily command view: excellent match count, recommended first application, interview probability signals, and what to do next — computed from your local profile and discovered jobs, not a generic feed.

### Onboarding — Guided Setup

<p align="center">
  <img src="assets/images/onboarding.png" alt="HirePilot four-step onboarding" width="90%" />
</p>

Four steps: upload resume → confirm parsed profile → set location and search keywords → launch discovery. No account creation step. No email verification wall.

### Resume Upload

<p align="center">
  <img src="assets/images/resume-upload.png" alt="Resume upload with format support" width="90%" />
</p>

Drop a PDF, DOCX, TXT, or Markdown file. HirePilot extracts roles, skills, experience, and salary signals immediately and builds the foundation for everything downstream.

### Career Command Center

<p align="center">
  <img src="assets/images/career-command-center.png" alt="Career command center recommendations" width="90%" />
</p>

Answers the questions that matter each morning: what to apply to today, which role has the best salary fit, where interview probability is highest, and what skills to learn this week.

### Job Discovery

<p align="center">
  <img src="assets/images/job-discovery.png" alt="Job discovery with filters and source labels" width="90%" />
</p>

Browse discovered roles with source labels (`via LinkedIn Jobs`, `via Greenhouse`, etc.), paginated results, optional location filters, and editable search keywords that drive multi-board discovery.

### Resume Intelligence

<p align="center">
  <img src="assets/images/resume-intelligence.png" alt="Evidence-backed resume intelligence" width="90%" />
</p>

Maps job requirements to evidence from your resume. Every tailored claim traces back to a source with a confidence score — no fabricated experience.

### Company Research

<p align="center">
  <img src="assets/images/company-research.png" alt="Company intelligence panel" width="90%" />
</p>

Company overview, tech stack signals, funding context, and interview process notes — stored locally for each shortlisted role so you walk into conversations prepared.

### Interview Preparation

<p align="center">
  <img src="assets/images/interview-preparation.png" alt="Interview preparation pack" width="90%" />
</p>

Role-specific question packs and talking points grounded in the job description and the overlap with your profile — not generic interview trivia.

### Tailored Resume

<p align="center">
  <img src="assets/images/tailored-resume.png" alt="Tailored resume and cover letter output" width="90%" />
</p>

Generated resume variants, cover letters, and outreach drafts per opportunity. Review in the Application Pack viewer, copy, or download PDF — never auto-sent.

### Application Pipeline

<p align="center">
  <img src="assets/images/application-dashboard.png" alt="Application pipeline kanban" width="90%" />
</p>

Track applications from wishlist through offer. HirePilot prepares materials; **you** decide when and whether to submit.

### Career Report

<p align="center">
  <img src="assets/images/career-report.png" alt="Weekly career report" width="90%" />
</p>

Weekly insights, trending skills across your shortlist, and learning recommendations from the Learning Engine — a feedback loop that improves over time via Career Memory.

---

## Features

HirePilot is modular by design. Each module has a clear job; together they form a career OS.

| Module | What it does |
|--------|----------------|
| **Resume Intelligence** | Parses PDF/DOCX/TXT/Markdown into a structured profile — roles, skills, experience, salary range |
| **Career Knowledge Graph** | Links profile nodes to skills, roles, and evidence in PostgreSQL |
| **AI Job Discovery** | Queries 13+ sources in parallel via Celery workers — non-blocking UI |
| **Match Scoring** | Multi-dimensional fit: technical match, salary, location, growth, remote preference, interview probability |
| **Resume Tailoring** | Job-specific resume variants using only uploaded resume evidence |
| **Cover Letter & Outreach** | Cover letters, recruiter messages, referral requests — separate AI calls per asset type |
| **Interview Preparation** | Question packs and prep notes per shortlisted role |
| **Evidence Engine** | Requirement → resume evidence mapping with confidence scores |
| **Company Intelligence** | Local company research per job — stack, culture signals, interview process |
| **Career Command Center** | Morning briefing with prioritized actions and strategic recommendations |
| **Learning Engine** | Detects trending skills in your shortlist; suggests what to learn next |
| **Career Memory** | Persists local career context so recommendations compound over time |
| **Location Filters** | Country, city (with alias support), remote/hybrid/on-site, global remote |
| **Search Keywords** | Suggested + custom keywords that drive aggregator searches after parsing |
| **Application Safety** | `APPLICATION_SUBMISSION_ENABLED=false` by default — manual approval always |

### Job sources

Greenhouse · Lever · Ashby · SmartRecruiters · Company career pages · LinkedIn Jobs · Indeed · Naukri · Jobicy · Himalayas · Remotive · Arbeitnow · Remote OK

Adapter code lives in `backend/app/services/job_sources/`. Community contributions welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).

---

## Quick Start

```bash
git clone https://github.com/siliconroots/hirepilot.git
cd hirepilot
cp .env.example .env
docker compose up --build
```

Open **http://localhost:3000** → upload your resume → confirm your profile → run discovery.

That is the entire setup. No account. No API key required if you use the bundled Ollama stack.

| Service | URL |
|---------|-----|
| App | http://localhost:3000 |
| API | http://localhost:8000 |
| API docs | http://localhost:8000/docs |

---

## Installation

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) 24+
- [Docker Compose](https://docs.docker.com/compose/install/) v2+
- [Git](https://git-scm.com/)
- LLM: **Ollama** (included in Docker Compose) or **OpenAI** (optional)

Full guide: [docs/INSTALLATION.md](docs/INSTALLATION.md)

### Environment

```bash
cp .env.example .env
```

Default — fully local:

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.1:8b
APPLICATION_SUBMISSION_ENABLED=false
```

Optional cloud LLM:

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
```

First boot pulls the Ollama model. Allow a few minutes on slower connections.

---

## Architecture

<p align="center">
  <img src="docs/images/architecture.png" alt="HirePilot architecture diagram" width="90%" />
</p>

| Service | Role |
|---------|------|
| **Frontend** | Next.js 16 — dashboard, onboarding, filters, application pack viewer |
| **Backend** | FastAPI — profile, discovery, scoring, intelligence, REST API |
| **Workers** | Celery — background discovery, application prep, agent tasks |
| **Beat** | Celery Beat — scheduled morning career OS automation |
| **PostgreSQL** | Profiles, jobs, applications, generated assets, knowledge graph |
| **Redis** | Celery broker and result backend |
| **Ollama** | Default local LLM — no external API required |
| **Playwright** | Browser automation for boards that require it (Indeed, Naukri) |

Deep dive: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) · Mermaid diagram included.

---

## Folder structure

```
hirepilot/
├── assets/images/              # README hero, screenshots, demo, social preview
├── backend/
│   ├── app/
│   │   ├── api/                # FastAPI routes
│   │   ├── core/               # Config, logging
│   │   ├── db/                 # Database session
│   │   ├── models/             # SQLAlchemy entities
│   │   ├── schemas/            # Pydantic DTOs
│   │   ├── services/           # Business logic
│   │   │   ├── job_sources/    # Per-source adapters (ATS, aggregators, feeds)
│   │   │   └── application/    # Preparer, safety gate
│   │   └── workers/            # Celery app, tasks, scheduler
│   └── tests/
├── docs/                       # Extended documentation
├── frontend/
│   ├── app/                    # Next.js App Router
│   ├── components/             # UI components
│   └── lib/                    # API client, utilities
├── scripts/                    # Asset generation, tooling
├── data/                       # Local uploads (gitignored)
├── docker-compose.yml
├── .env.example
└── LICENSE                     # MIT License
```

---

## How it works

1. **Upload resume** — PDF, DOCX, TXT, or Markdown
2. **Extract profile** — name, title, skills, roles, experience, salary signals
3. **Build Career Knowledge Graph** — link evidence to skills and roles in PostgreSQL
4. **Configure preferences** — location, work mode, search keywords
5. **Search jobs** — Celery workers query ATS boards and aggregators in parallel
6. **Read job descriptions** — parse requirements from each listing
7. **Score matches** — multi-dimensional fit with shortlist threshold
8. **Tailor resume** — evidence-backed variants per shortlisted job
9. **Generate cover letter & outreach** — role-specific drafts for manual review
10. **Prepare interview pack** — questions, talking points, company research
11. **Morning briefing** — Career Command Center prioritizes your day
12. **You review and submit** — HirePilot never applies on your behalf

---

## Privacy

HirePilot is built for people who want control over career data.

| Principle | Detail |
|-----------|--------|
| **Runs locally** | Full stack via Docker Compose on your machine |
| **No account** | No signup, login, or SiliconRoots cloud backend |
| **No tracking** | No analytics pixels, telemetry, or usage beacons |
| **Resume stays local** | `./data/uploads` on your Docker host |
| **Database stays local** | PostgreSQL in your Docker network |
| **External requests** | Only to your configured LLM provider and public job source URLs |

Read the full model: [docs/PRIVACY.md](docs/PRIVACY.md)

---

## Roadmap

| Status | Focus |
|--------|-------|
| ✅ **Completed** | Resume parsing, onboarding, 13+ source discovery, scoring, location filters, application prep, Career Command Center, OSS docs |
| 🚧 **In Progress** | Job source reliability (Indeed/Naukri), application review UI, CI pipeline, production screenshot assets |
| 📋 **Future** | Custom job source plugins, browser extension, mobile UI, published Docker images, team mode |

Full roadmap: [docs/ROADMAP.md](docs/ROADMAP.md)

---

## FAQ

**Does HirePilot submit applications automatically?**  
No. `APPLICATION_SUBMISSION_ENABLED=false` by default. You review and submit manually.

**Can I use OpenAI instead of Ollama?**  
Yes. Set `LLM_PROVIDER=openai` and your API key in `.env`.

**Which job boards are supported?**  
13+ sources including Greenhouse, Lever, LinkedIn, Indeed, Naukri, and remote boards. See [docs/FAQ.md](docs/FAQ.md).

**Can I self-host on a VPS?**  
Yes — but there is no built-in auth. Protect ports with a firewall or reverse proxy.

More answers: [docs/FAQ.md](docs/FAQ.md)

---

## Contributing

We welcome bug reports, job source adapters, documentation improvements, and pull requests.

- [CONTRIBUTING.md](CONTRIBUTING.md) — development setup and PR process
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) — community standards
- [SECURITY.md](SECURITY.md) — report vulnerabilities privately

---

## Social preview

Set GitHub **Settings → General → Social preview** to:

```
assets/images/social-preview.png
```

Specs: [docs/IMAGE_ASSETS.md](docs/IMAGE_ASSETS.md) · Repository metadata: [docs/REPOSITORY.md](docs/REPOSITORY.md)

---

## Changelog

Release history: [CHANGELOG.md](CHANGELOG.md)

---

## Community

- **Issues:** [github.com/siliconroots/hirepilot/issues](https://github.com/siliconroots/hirepilot/issues)
- **Organization:** [github.com/siliconroots](https://github.com/siliconroots)

---

## License

**HirePilot is completely free and open source under the [MIT License](LICENSE).**

Copyright © 2026 [SiliconRoots](https://github.com/siliconroots)
