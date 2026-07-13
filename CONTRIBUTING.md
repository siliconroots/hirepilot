# Contributing to HirePilot

HirePilot is a flagship open-source project under the [SiliconRoots](https://github.com/siliconroots) organization. We care about craft — readable code, honest documentation, and features that respect user privacy.

**License:** All contributions are licensed under the [MIT License](LICENSE).

---

## Before you start

1. Read the [README](README.md) to understand what HirePilot is (and is not)
2. Check [docs/ROADMAP.md](docs/ROADMAP.md) and open issues to avoid duplicate work
3. For security issues, read [SECURITY.md](SECURITY.md) — do not open public issues

---

## Ways to contribute

| Type | How |
|------|-----|
| Bug reports | [Bug Report](.github/ISSUE_TEMPLATE/bug_report.md) template |
| Feature requests | [Feature Request](.github/ISSUE_TEMPLATE/feature_request.md) template |
| Questions | [Question](.github/ISSUE_TEMPLATE/question.md) template |
| Code | Pull requests — see below |
| Job source adapters | `backend/app/services/job_sources/` |
| Documentation | README, `docs/`, inline comments |
| Assets | Real screenshots to replace placeholders — [docs/IMAGE_ASSETS.md](docs/IMAGE_ASSETS.md) |

---

## Development setup

### Prerequisites

- Docker and Docker Compose
- Git
- (Optional) Python 3.12+ and Node.js 22+ for local development outside Docker

### Run the full stack

```bash
git clone https://github.com/siliconroots/hirepilot.git
cd hirepilot
cp .env.example .env
docker compose up --build
```

App: http://localhost:3000 · API docs: http://localhost:8000/docs

### Backend (local)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest
```

### Frontend (local)

```bash
cd frontend
npm install
npm run build
```

---

## Pull request process

1. **Fork** and branch from `main`
2. **Keep PRs focused** — one concern per pull request when possible
3. **Test** — backend tests; verify `docker compose up --build` still works
4. **Update docs** when behavior, APIs, or setup steps change
5. **Complete the PR template**
6. **Wait for review**

### Branch naming

- `feat/short-description`
- `fix/short-description`
- `docs/short-description`
- `chore/short-description`

### Commit messages

Use clear, imperative messages:

```
feat: add Remote OK keyword filtering
fix: sanitize country names from city location filters
docs: expand FAQ with Ollama troubleshooting
```

---

## Code guidelines

### Backend (Python)

- Follow patterns in `backend/app/services/`
- Add tests in `backend/tests/` for non-trivial logic
- Keep job source adapters isolated under `job_sources/`
- Never enable automatic application submission by default

### Frontend (TypeScript / React)

- Match existing Tailwind patterns and `hp-*` design tokens
- Prefer server components; use `"use client"` only when needed
- Centralize API calls in `frontend/lib/api.ts`

### Product principles

- **Local-first** — works without a cloud account
- **Evidence-based** — generated resumes trace to uploaded resume data
- **Safety boundary** — submission stays manual unless explicitly configured

---

## Adding a job source

1. Create an adapter in `backend/app/services/job_sources/`
2. Implement `JobSource` from `base.py`
3. Register in `job_search.default_job_sources()`
4. Add metadata to `job_sources/registry.py`
5. Add tests in `backend/tests/test_job_sources.py`
6. Document in README and [docs/FAQ.md](docs/FAQ.md)

---

## Documentation

- Cross-link related docs ([README](README.md) ↔ [docs/](docs/))
- Mention the MIT License where licensing matters
- Write like a human maintainer, not a template generator
- Image specs: [docs/IMAGE_ASSETS.md](docs/IMAGE_ASSETS.md)

---

## Code of Conduct

All participants must follow our [Code of Conduct](CODE_OF_CONDUCT.md).

---

## Questions?

Open a [Question issue](.github/ISSUE_TEMPLATE/question.md) or read the [FAQ](docs/FAQ.md).
