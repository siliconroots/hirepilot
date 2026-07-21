# Image Asset Specifications

Production image specs for HirePilot. Assets follow the **SiliconRoots** visual language shared with StackPilot:

- Surfaces: `#0a0e17` / `#0f1520` (dark) · `#f4f7fb` (light)
- Accent: `#007BFF` / `#00C2FF`
- Typography: Poppins + JetBrains Mono
- Conversational AI surfaces — not ops StatCard dashboards

---

## Brand palette

| Token | Hex | Usage |
|-------|-----|-------|
| Surface | `#0a0e17` | App background (dark) |
| Raised | `#0f1520` | Cards / panels |
| Accent | `#007BFF` | Primary actions |
| Accent light | `#00C2FF` | Labels, highlights |
| Text | `#f1f5f9` | Primary text (dark) |
| Muted | `#9ca3af` | Secondary text |

---

## Required assets (`assets/images/`)

| File | Size | Notes |
|------|------|-------|
| `hero.png` | 1600×900 | README / website banner |
| `social-preview.png` | 1280×640 | GitHub Open Graph |
| `demo.gif` | ~1280×800 | Full workflow walkthrough |
| `dashboard.png` | 1440×900 | Live AI briefing (dark) |
| `dark-mode.png` | 1440×900 | Dark theme briefing |
| `light-mode.png` | 1440×900 | Light theme briefing |
| `resume-upload.png` | 1440×900 | Upload |
| `onboarding.png` | 1440×900 | Guided setup |
| `career-command-center.png` | 1440×900 | Command Center alias |
| `career-profile.png` | 1440×900 | Career profile |
| `job-discovery.png` | 1440×900 | Discovery |
| `resume-intelligence.png` | 1440×900 | Evidence map |
| `resume-tailoring.png` | 1440×900 | Tailoring |
| `cover-letter-generation.png` | 1440×900 | Cover letter |
| `company-intelligence.png` | 1440×900 | Company intel |
| `salary-analysis.png` | 1440×900 | Salary fit |
| `interview-preparation.png` | 1440×900 | Interview pack |
| `application-tracker.png` | 1440×900 | Career Journey |
| `career-timeline.png` | 1440×900 | Timeline alias |
| `weekly-report.png` | 1440×900 | Weekly summary |
| `settings.png` | 1440×900 | Settings |

Compatibility aliases also exist: `company-research.png`, `tailored-resume.png`, `salary-intelligence.png`, `career-knowledge-graph.png`, `career-memory.png`.

---

## Generation

```bash
# HTML product surfaces + compose hero/social/demo + website sync
python3 scripts/marketing-shots/generate.py

# Optional: overlay live Command Center from running app
cd frontend && npm run build && npm start
# chrome headless → assets/images/dashboard.png (and dark-mode / career-command-center)
```

Light mode is captured from `pages/light-mode.html` (dashboard HTML with light CSS overrides).

---

## Website sync

PNGs used by the product gallery are copied into:

`../siliconroots.github.io/assets/screenshots/`

The HirePilot section on [products.html](https://siliconroots.github.io/products.html#hirepilot) uses the same filenames as this repository.
