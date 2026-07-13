# Security Policy

HirePilot is a local-first application. Security starts with keeping your instance private, your `.env` file secret, and your Docker host patched.

---

## Supported versions

| Version | Supported |
|---------|-----------|
| `main` branch | ✅ Active development |
| Latest release tag | ✅ Recommended for production use |
| Older releases | ❌ Not supported |

---

## Reporting a vulnerability

**Please do not open a public GitHub issue for security vulnerabilities.**

Instead:

1. Use [GitHub Private Vulnerability Reporting](https://github.com/siliconroots/hirepilot/security/advisories/new) if enabled on the repository, **or**
2. Contact the SiliconRoots maintainers through the organization's official channel listed on [github.com/siliconroots](https://github.com/siliconroots)

Include:

- Description of the vulnerability
- Steps to reproduce
- Impact assessment (data exposure, RCE, etc.)
- Affected version or commit
- Suggested fix (if you have one)

We aim to acknowledge reports within **72 hours** and provide a status update within **7 days**.

---

## Security model

### What HirePilot does

- Runs entirely on infrastructure you control (Docker Compose by default)
- Stores resumes, profiles, and jobs in your local PostgreSQL instance
- Sends requests only to configured LLM providers and public job source URLs
- Disables automatic application submission by default

### What you are responsible for

- Securing your Docker host and network
- Protecting `.env` secrets (`OPENAI_API_KEY`, database credentials)
- Not exposing ports `3000`, `8000`, `5432`, or `6379` to the public internet without authentication
- Keeping Docker images and dependencies updated
- Reviewing generated application materials before submission

---

## Known considerations

| Area | Note |
|------|------|
| **No built-in auth** | HirePilot assumes a single local user. Do not deploy publicly without adding authentication. |
| **LLM providers** | Resume text is sent to your configured LLM (Ollama locally, or OpenAI if configured). |
| **Job scraping** | Playwright and HTTP clients fetch public job listings. Respect source terms of service. |
| **File uploads** | Resume uploads are stored on disk. Restrict filesystem access on shared machines. |

---

## Safe deployment checklist

- [ ] Run behind a firewall or on localhost only
- [ ] Use strong PostgreSQL credentials in production (change defaults from `.env.example`)
- [ ] Keep `APPLICATION_SUBMISSION_ENABLED=false` unless you fully understand the implications
- [ ] Rotate API keys periodically
- [ ] Pull latest releases for security patches

---

## MIT License

HirePilot is provided under the [MIT License](LICENSE) without warranty. See the license for full terms.
