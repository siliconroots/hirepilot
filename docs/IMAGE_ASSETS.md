# Image Asset Specifications

Production-ready image specs for HirePilot marketing assets. Current files in `assets/images/` and `docs/images/` are **branded placeholders** — replace them before the public launch announcement.

All assets should follow SiliconRoots visual language: dark navy background, blue accent (`#3B82F6`), clean typography, premium SaaS aesthetic (think Supabase, Vercel, Linear).

---

## Brand palette

| Token | Hex | Usage |
|-------|-----|-------|
| Background | `#080F23` | Primary dark background |
| Surface | `#0F172A` | Cards, panels |
| Accent | `#3B82F6` | Buttons, highlights, badges |
| Accent light | `#93C5FD` | Labels, secondary emphasis |
| Text | `#E2E8F0` | Primary text |
| Muted | `#94A3B8` | Captions, hints |

Typography: Inter, SF Pro, or similar geometric sans-serif.

---

## Hero — `assets/images/hero.png`

| Property | Value |
|----------|-------|
| **Purpose** | Primary README banner — first thing visitors see |
| **Resolution** | 1600 × 900 px (16:9) |
| **Format** | PNG, optimized for GitHub rendering |
| **Style** | Dark gradient background, centered product mockup, subtle glow |
| **Content** | HirePilot dashboard mockup showing morning briefing, match count, recommended job card. "SiliconRoots HirePilot" wordmark. Tagline: "Your Personal AI Career Operating System". MIT badge. |
| **Where used** | Top of README.md |

---

## Social preview — `assets/images/social-preview.png`

| Property | Value |
|----------|-------|
| **Purpose** | GitHub Open Graph / social sharing card |
| **Resolution** | 1280 × 640 px (2:1) |
| **Format** | PNG |
| **Style** | Bold title left-aligned, product screenshot right, dark gradient |
| **Content** | "HirePilot" large title, "Local-first AI Career OS" subtitle, MIT License badge, minimal UI chrome screenshot |
| **Where used** | GitHub repo social preview settings |

---

## Demo — `assets/images/demo.gif`

| Property | Value |
|----------|-------|
| **Purpose** | Animated product walkthrough |
| **Resolution** | 1280 × 720 px |
| **Format** | GIF or MP4 (convert to GIF for README) |
| **Duration** | 15–30 seconds, looped |
| **Style** | Screen recording with subtle cursor, no watermark |
| **Content** | Upload resume → review profile → set keywords → run discovery → view scored jobs → open tailored resume |
| **Where used** | README Demo section |

---

## Screenshots (1440 × 900 px each)

All screenshots: dark theme, real product UI (not mockups), subtle browser chrome optional.

### `dashboard.png`

**Shows:** Morning briefing header, excellent match count, recommended application card, job source stats panel.
**Caption:** Daily career briefing with match scores and next actions.

### `onboarding.png`

**Shows:** Four-step stepper (Upload → Review → Discover → Dashboard), split layout.
**Caption:** Guided onboarding from resume to first discovery run.

### `resume-upload.png`

**Shows:** Drag-and-drop upload zone, supported format badges (PDF, DOCX, TXT, MD).
**Caption:** Resume upload with instant parsing.

### `career-command-center.png`

**Shows:** "What should I do today?" panel, salary and interview probability cards.
**Caption:** Strategic daily recommendations.

### `job-discovery.png`

**Shows:** Job cards with source labels ("via LinkedIn Jobs"), location filter sidebar, keyword chips.
**Caption:** Multi-source discovery with filters and keywords.

### `resume-intelligence.png`

**Shows:** Evidence report mapping requirements to resume skills with confidence %.
**Caption:** Evidence-backed resume intelligence.

### `company-research.png`

**Shows:** Company overview, tech stack, funding, interview process sections.
**Caption:** Local company intelligence per shortlisted role.

### `interview-preparation.png`

**Shows:** Generated interview questions and talking points for a specific role.
**Caption:** Role-specific interview preparation packs.

### `tailored-resume.png`

**Shows:** Side-by-side or tabbed view of base resume vs. tailored variant for a job.
**Caption:** Job-specific resume tailoring output.

### `application-dashboard.png`

**Shows:** Kanban pipeline — Wishlist through Offer columns with a job card in Wishlist.
**Caption:** Application pipeline from discovery to offer.

### `career-report.png`

**Shows:** Weekly insights, trending skills chart or list, learning recommendations.
**Caption:** Career report with learning signals.

---

## Architecture — `docs/images/architecture.png`

| Property | Value |
|----------|-------|
| **Purpose** | System architecture diagram for README and docs |
| **Resolution** | 1600 × 1000 px |
| **Format** | PNG or SVG |
| **Style** | Clean boxes-and-arrows, dark background, labeled services |
| **Content** | User → Next.js Frontend → FastAPI Backend → PostgreSQL / Redis / Celery Workers → Ollama / Playwright / Job Sources. Arrows for data flow. |
| **Where used** | README Architecture section, docs/ARCHITECTURE.md |

---

## Generation tips (AI or design tools)

0. **Quick placeholders:** run `python3 scripts/generate_placeholder_assets.py` from the repo root
1. Capture real screenshots from `localhost:3000` running in Docker
2. Use consistent 1440×900 viewport in browser dev tools
3. Apply subtle outer shadow and rounded corners for README polish
4. Optimize PNGs with `pngquant` or `optipng` (target < 500 KB each)
5. For hero and social preview, composite screenshot into branded template in Figma

---

## File checklist before launch

- [ ] `assets/images/hero.png`
- [ ] `assets/images/social-preview.png`
- [ ] `assets/images/demo.gif`
- [ ] All 11 screenshot PNGs
- [ ] `docs/images/architecture.png`
- [ ] GitHub social preview configured to `assets/images/social-preview.png`
