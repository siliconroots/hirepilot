# Frequently Asked Questions

Answers to common questions about [HirePilot](https://github.com/siliconroots/hirepilot).

HirePilot is free and open source under the [MIT License](../LICENSE).

---

## General

### What is HirePilot?

HirePilot is a local-first AI Career Operating System. It parses your resume, discovers jobs from multiple sources, scores fit, and prepares tailored application assets — all on your machine.

It is **not** a job board, ATS checker, or resume SaaS.

### Is HirePilot free?

Yes. HirePilot is completely free and open source under the MIT License. No subscription, no paywall, no premium tier.

### Do I need to create an account?

No. There is no signup, login, or cloud account. Upload your resume and start.

---

## Privacy & Data

### Where is my resume stored?

On your machine. Uploaded files go to `./data/uploads` on your Docker host. Profile and job data live in your local PostgreSQL database.

See [PRIVACY.md](PRIVACY.md) for the full privacy model.

### Does HirePilot send my resume to the cloud?

Only if you configure an external LLM provider (e.g. OpenAI). With the default **Ollama** setup, AI inference runs locally inside Docker.

Job discovery fetches public job listings from configured sources — your resume is not sent to job boards.

### Is there any tracking or analytics?

No. HirePilot does not include analytics pixels, telemetry, or usage tracking.

---

## Setup & Installation

### What are the requirements?

- Docker 24+
- Docker Compose v2+
- ~8 GB RAM recommended (Ollama model + Playwright)
- Git

Full guide: [INSTALLATION.md](INSTALLATION.md)

### How long does first boot take?

Docker builds images on first run. Ollama also pulls the configured model (`llama3.1:8b` by default) — allow 5–15 minutes on first boot depending on your connection.

### Can I use OpenAI instead of Ollama?

Yes. Set in `.env`:

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
```

Ollama remains the recommended default for fully local operation.

### Can I self-host on a VPS?

Yes, but HirePilot has no built-in authentication. Only deploy on a VPS you control and protect with a firewall or reverse proxy with auth. The default setup assumes a single local user.

---

## Job Discovery

### Which job boards does HirePilot search?

| Category | Sources |
|----------|---------|
| ATS | Greenhouse, Lever, Ashby, SmartRecruiters |
| Company sites | Career page scraper |
| Job boards | LinkedIn Jobs, Indeed, Naukri |
| Remote | Jobicy, Himalayas, Remotive, Arbeitnow, Remote OK |

Sources are configured in `backend/app/services/job_search.py`.

### Why did I get zero jobs from a source?

Some boards use anti-bot measures. Indeed and Naukri use Playwright and may return zero results depending on network conditions. Other sources (Greenhouse, remote feeds) tend to be more reliable.

### How do search keywords work?

After resume parsing, HirePilot suggests keywords from your role, target roles, and skills. You can toggle suggestions and add custom keywords. These drive searches on LinkedIn, Indeed, and other aggregators.

### Can I filter by location?

Yes. Set home country, target countries, cities, work mode (remote/hybrid/on-site), and global remote preferences during onboarding or on the dashboard.

---

## Applications & Safety

### Does HirePilot submit applications automatically?

**No.** Application submission is disabled by default:

```env
APPLICATION_SUBMISSION_ENABLED=false
```

HirePilot prepares resumes, cover letters, and outreach drafts. You review and submit manually.

### How does match scoring work?

Jobs are scored across multiple dimensions: technical match, salary fit, location, career growth, company reputation, remote preference, and learning opportunity. Shortlisted jobs exceed a configurable threshold (default 75+).

### What is the Evidence Engine?

For each shortlisted job, HirePilot maps requirements to evidence from your uploaded resume and assigns confidence scores. Generated resumes are grounded in this evidence.

---

## Troubleshooting

### localhost:3000 is not responding

Ensure Docker Compose is running:

```bash
docker compose ps
docker compose logs frontend backend
```

Common causes: backend still starting, Ollama model still downloading, or a hung API call. Restart:

```bash
docker compose restart frontend backend
```

### The page shows "Upload resume" after I already onboarded

This was fixed in recent versions. Pull latest `main`, rebuild, and hard-refresh. If it persists, check that the profile API returns `confirmed: true`:

```bash
curl http://localhost:8000/api/v1/profile
```

### Ollama is slow or out of memory

Try a smaller model:

```env
OLLAMA_MODEL=llama3.2:3b
```

Or switch to OpenAI for faster inference.

### Discovery takes a long time

Job discovery runs in the background via Celery. The dashboard stays responsive. First discovery across 13 sources can take several minutes.

---

## Contributing

### How do I contribute?

Read [CONTRIBUTING.md](../CONTRIBUTING.md). Bug reports, feature requests, job source adapters, and documentation improvements are all welcome.

### How do I report a security issue?

Follow [SECURITY.md](../SECURITY.md). Do not open public issues for vulnerabilities.

---

## License

HirePilot is released under the [MIT License](../LICENSE).

Copyright © 2026 [SiliconRoots](https://github.com/siliconroots)
