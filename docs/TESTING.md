# Testing

How to verify HirePilot locally before opening a pull request.

HirePilot is MIT licensed. See [CONTRIBUTING.md](../CONTRIBUTING.md).

---

## Backend unit tests

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest
```

Or inside Docker:

```bash
docker compose exec backend python -m pytest
```

### What is covered

| Area | Tests |
|------|-------|
| Match scoring | Shortlist threshold, salary filtering, word-boundary matching |
| Location filters | Country/city/remote filters, city alias sanitization |
| Job sources | Adapter registry and parsing helpers |
| Application safety | Submission blocked before manual approval |

Add tests in `backend/tests/` for any non-trivial logic you introduce.

---

## Frontend build

```bash
cd frontend
npm install
npm run build
```

Confirms TypeScript types and Next.js production build succeed.

---

## Full stack smoke test

```bash
docker compose up --build
```

| Check | Command / action |
|-------|------------------|
| Backend health | `curl http://localhost:8000/health` |
| Frontend loads | Open http://localhost:3000 |
| API docs | Open http://localhost:8000/docs |
| Profile API | `curl http://localhost:8000/api/v1/profile` (after onboarding) |

---

## Manual QA checklist

Use this before release candidates or significant UI changes.

### Onboarding

- [ ] Upload PDF resume — profile fields populate
- [ ] Confirm profile — no redirect loop to upload screen
- [ ] Set location preferences and search keywords
- [ ] Discovery starts in background — UI stays responsive

### Job discovery

- [ ] Jobs appear with source labels
- [ ] Location filters narrow results when applied
- [ ] Pagination works (6 jobs per page)
- [ ] Excellent matches tab filters correctly

### Application preparation

- [ ] **Prepare application** queues background task
- [ ] Application Pack viewer shows resume, cover letter, outreach tabs
- [ ] PDF download works for tailored resume
- [ ] Regenerate with AI replaces placeholder content
- [ ] Status reaches `pending_review`

### Safety

- [ ] Application submission blocked with default `.env`
- [ ] No auto-prepare on discovery — manual prepare only

---

## Troubleshooting test failures

| Issue | Fix |
|-------|-----|
| `ModuleNotFoundError: sqlalchemy` | Activate venv and `pip install -r requirements.txt` |
| Docker backend unhealthy | Check `docker compose logs backend ollama` |
| Frontend build TypeScript errors | Run `npm run build` locally and fix reported files |

More: [FAQ.md](FAQ.md) · [INSTALLATION.md](INSTALLATION.md)

---

## Related

- [Contributing](../CONTRIBUTING.md)
- [Architecture](ARCHITECTURE.md)
- [Deployment](DEPLOYMENT.md)
