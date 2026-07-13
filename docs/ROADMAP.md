# Roadmap

The HirePilot roadmap tracks what is shipped, what is in progress, and what is planned next.

HirePilot is an MIT-licensed open-source project maintained by [SiliconRoots](https://github.com/siliconroots).

---

## Completed

| Area | Delivered |
|------|-----------|
| **Core platform** | Docker Compose stack — Frontend, Backend, PostgreSQL, Redis, Celery, Ollama |
| **Resume parsing** | PDF, DOCX, TXT, Markdown with profile extraction |
| **Onboarding** | Four-step flow with editable profile, salary, location, and keywords |
| **Career graph** | Local knowledge graph from parsed resume |
| **Job discovery** | 13+ sources — ATS, LinkedIn, Indeed, Naukri, remote boards |
| **Scoring** | Multi-dimensional match scoring with shortlist threshold |
| **Location filters** | Country, city, remote/hybrid/on-site, global remote |
| **Search keywords** | Suggested + custom keywords for multi-board search |
| **Application prep** | Tailored resume, cover letter, outreach, interview prep |
| **Intelligence** | Company research, salary analysis, evidence reports |
| **Command center** | Morning briefing with daily recommendations |
| **Agents** | Discovery, resume intelligence, company research, learning, career memory |
| **Safety** | Manual submission gate — no auto-apply |
| **OSS governance** | README, CONTRIBUTING, SECURITY, issue templates, changelog |

---

## In Progress

| Area | Status |
|------|--------|
| **Job source reliability** | Hardening Indeed/Naukri Playwright selectors; LinkedIn rate-limit backoff |
| **Application review UI** | Full-screen asset review before submission |
| **Global coverage** | Expanded country/city catalog beyond India/US/UK/CA/DE/SG/AU |
| **Production assets** | Replace placeholder README screenshots with real product captures |
| **CI pipeline** | GitHub Actions for backend tests and Docker build verification |

---

## Future

| Area | Description |
|------|-------------|
| **Custom job sources** | Plugin interface for community-contributed source adapters |
| **Salary localization** | Currency-aware salary display (USD, EUR, INR, GBP) |
| **Browser extension** | One-click save jobs from LinkedIn/Indeed into HirePilot |
| **Mobile-friendly UI** | Responsive layouts for phone and tablet review |
| **Multi-profile mode** | Separate profiles for different target roles |
| **Team mode** | Shared shortlist for career coaches and mentors (self-hosted) |
| **Export pack** | ZIP export of all prepared assets per application |
| **Webhook integrations** | Notify Slack/Discord when new excellent matches appear |
| **Published Docker images** | Pre-built images on GitHub Container Registry |

---

## How priorities are set

1. **Local-first and privacy** — features that keep data on the user's machine
2. **Evidence-based output** — no fabricated resume claims
3. **Safety boundary** — manual submission remains the default
4. **Community demand** — GitHub issues and discussions drive adapter priorities
5. **Source reliability** — job discovery quality over feature count

---

## Request a feature

Open a [Feature Request](../.github/ISSUE_TEMPLATE/feature_request.md) issue with your use case. PRs welcome — see [CONTRIBUTING.md](../CONTRIBUTING.md).

---

## Changelog

Shipped work is recorded in [CHANGELOG.md](../CHANGELOG.md).
