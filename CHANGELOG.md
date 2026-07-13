# Changelog

All notable changes to HirePilot are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

HirePilot is free and open source under the [MIT License](LICENSE).

---

## [Unreleased]

### Added

- Branded placeholder image assets (`assets/images/`, `docs/images/`) with generation script
- World-class open-source documentation — README, CONTRIBUTING, SECURITY, FAQ, Roadmap, repository metadata
- GitHub issue and pull request templates, release template
- Search keywords editor during onboarding and on dashboard
- Location filters: country, city, remote/hybrid/on-site, global remote
- Multi-source job discovery (13+ sources)
- Job source labels in UI ("via LinkedIn Jobs", etc.)
- Background Celery job discovery (non-blocking dashboard)
- Application Pack viewer with PDF download and regenerate flow
- Dark/light theme toggle

### Changed

- Morning briefing no longer blocks page load with heavy LLM prep
- Application preparation runs in Celery background tasks with polling
- Auto-prepare disabled — manual prepare only
- Onboarding gate fixed — confirmed users no longer redirected during search

### Fixed

- Location filter ignored city selection when country names were saved as cities (e.g. "India")
- City alias matching (Bangalore/Bengaluru, Gurgaon/Gurugram)
- Resume parser false positives (Java/JavaScript, Go/goals)
- Homepage hang when synchronous asset preparation blocked API
- India-only hardcoded job filter removed for global users

---

## [0.1.0] - 2026-07-13

### Added

- Initial public release of SiliconRoots HirePilot
- Local-first Docker Compose stack (Frontend, Backend, PostgreSQL, Redis, Celery, Ollama)
- Resume upload and parsing (PDF, DOCX, TXT, Markdown)
- Career profile confirmation flow
- Career Knowledge Graph storage
- Job discovery, scoring, and shortlisting
- Application preparation (resume, cover letter, outreach, interview prep)
- Career Command Center morning briefing
- Evidence Engine with confidence scores
- Company Intelligence and Salary Analyzer
- Learning Engine and Career Memory agents
- Manual application approval safety gate
- FastAPI REST API with OpenAPI docs
- Next.js dashboard UI

[Unreleased]: https://github.com/siliconroots/hirepilot/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/siliconroots/hirepilot/releases/tag/v0.1.0
