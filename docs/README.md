# HirePilot Documentation

Documentation for [HirePilot](https://github.com/siliconroots/hirepilot) — a local-first AI Career Operating System by [SiliconRoots](https://github.com/siliconroots).

**License:** [MIT License](../LICENSE) — free and open source.

---

## Start here

| Doc | When to read |
|-----|--------------|
| [README](../README.md) | Project overview, quick start, features |
| [Installation](INSTALLATION.md) | First-time Docker Compose setup |
| [FAQ](FAQ.md) | Common questions — read before opening an issue |

---

## Technical deep dives

| Doc | Contents |
|-----|----------|
| [Architecture](ARCHITECTURE.md) | Services, data flow, modules, job sources, mermaid diagram |
| [System Design](system_design.md) | Service breakdown, FastAPI endpoints, Celery asynchronous worker setup, PostgreSQL models |
| [Docker Deployment](docker.md) | Container architecture, network mappings, environment configurations |
| [Local Development](development.md) | Installing requirements, running unit tests, setting up Next.js on localhost |
| [Resume Intelligence](resume_intelligence.md) | PDF/DOCX parsers, text sanitizers, LLM structured outputs extraction |
| [Career Knowledge Graph](career_knowledge_graph.md) | Skills and role relational node-edge models stored in PostgreSQL |
| [AI Job Discovery](job_discovery.md) | Celery-based parallel scraper adapters (13+ boards), match scoring |
| [Interview Engine](interview_engine.md) | Custom behavioral questions, troubleshooting scenarios, STAR answer generator |
| [Troubleshooting](troubleshooting.md) | Fixes for Ollama connectivity, Postgres migration locks, Celery worker hangs |
| [Privacy](PRIVACY.md) | What stays local, what leaves your machine |
| [Deployment](DEPLOYMENT.md) | VPS, production topology, security checklist |
| [Testing](TESTING.md) | Unit tests, manual QA checklist |
| [Roadmap](ROADMAP.md) | Completed, in progress, planned |

---

## Release & branding

| Doc | Contents |
|-----|----------|
| [Image Assets](IMAGE_ASSETS.md) | Screenshot and marketing image specifications |
| [Repository Metadata](REPOSITORY.md) | GitHub description, topics, labels, social preview |
| [Changelog](../CHANGELOG.md) | Release history |

Regenerate placeholder images:

```bash
python3 scripts/generate_placeholder_assets.py
```

---

## Contributing & governance

| Doc | Contents |
|-----|----------|
| [Contributing](../CONTRIBUTING.md) | Dev setup, PR process, job source guide |
| [Code of Conduct](../CODE_OF_CONDUCT.md) | Community standards |
| [Security](../SECURITY.md) | Vulnerability reporting |

Issue templates: [.github/ISSUE_TEMPLATE/](../.github/ISSUE_TEMPLATE/)

---

## API reference

When the stack is running locally:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health: http://localhost:8000/health

---

<p align="center">
  <strong>SiliconRoots · HirePilot</strong><br />
  MIT License · Local-first · Evidence-based · You stay in control
</p>
